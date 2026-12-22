package com.luoyang.museum.controller;

import com.baomidou.mybatisplus.core.toolkit.Wrappers;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.luoyang.museum.common.BizException;
import com.luoyang.museum.common.Result;
import com.luoyang.museum.entity.ChatMessage;
import com.luoyang.museum.entity.ChatSession;
import com.luoyang.museum.mapper.ChatMessageMapper;
import com.luoyang.museum.mapper.ChatSessionMapper;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.client.RestTemplate;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.net.URI;
import java.net.URLEncoder;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.List;
import java.util.Map;
import java.util.concurrent.CompletableFuture;

/**
 * 智能体接口。
 *
 * 两个入口：
 *   POST /api/agent/chat          一次性返回完整回答
 *   GET  /api/agent/chat/stream   SSE 流式返回，前端逐字显示
 *
 * 真正的推理在 Python 智能体服务（8081）里，这里只做转发和落库。
 */
@Tag(name = "智能体", description = "文物导览问答")
@RestController
@RequestMapping("/api/agent")
@RequiredArgsConstructor
public class AgentController {

    private final ChatSessionMapper chatSessionMapper;
    private final ChatMessageMapper chatMessageMapper;
    private final ObjectMapper objectMapper = new ObjectMapper();
    private final RestTemplate restTemplate = new RestTemplate();

    @Value("${app.ai.agent-url:http://127.0.0.1:8081/agent/chat}")
    private String agentUrl;

    @Value("${app.ai.agent-stream-url:http://127.0.0.1:8081/agent/chat/stream}")
    private String agentStreamUrl;

    /* ---------------- 非流式 ---------------- */

    @Operation(summary = "向讲解员提问（一次性返回）")
    @PostMapping("/chat")
    @SuppressWarnings("unchecked")
    public Result<Map<String, Object>> chat(@RequestBody Map<String, String> body) {
        String question = checkQuestion(body.getOrDefault("question", ""));
        String key = checkKey(body.getOrDefault("sessionKey", "guest"));

        Long sessionId = ensureSession(key);
        List<Map<String, String>> history = loadHistory(sessionId);
        saveMessage(sessionId, "user", question, null, null);

        Map<String, Object> payload = new java.util.HashMap<>();
        payload.put("question", question);
        payload.put("history", history);
        String lastConditions = loadLastConditions(sessionId);
        if (lastConditions != null) {
            payload.put("lastConditions", lastConditions);
        }

        Map<?, ?> resp;
        try {
            resp = restTemplate.postForObject(agentUrl, payload, Map.class);
        } catch (Exception e) {
            throw new BizException(503, "智能体服务未启动，请先运行 ai-service");
        }
        if (resp == null || !"200".equals(String.valueOf(resp.get("code")))) {
            throw new BizException(500, "智能体暂时无法回答，请稍后再试");
        }

        Map<String, Object> data = (Map<String, Object>) resp.get("data");
        String answer = String.valueOf(data.getOrDefault("answer", ""));
        saveMessage(sessionId, "assistant", answer, String.valueOf(data.get("intent")), toJson(data.get("conditions")));
        return Result.ok(data);
    }

    /* ---------------- 流式 ---------------- */

    @Operation(summary = "向讲解员提问（流式返回）")
    @GetMapping(value = "/chat/stream", produces = MediaType.TEXT_EVENT_STREAM_VALUE)
    public SseEmitter chatStream(@RequestParam String question,
                                 @RequestParam(required = false) String sessionKey) {
        String q = checkQuestion(question);
        String key = checkKey(sessionKey == null ? "guest" : sessionKey);

        Long sessionId = ensureSession(key);
        List<Map<String, String>> history = loadHistory(sessionId);
        saveMessage(sessionId, "user", q, null, null);

        SseEmitter emitter = new SseEmitter(300_000L);
        String historyJson;
        try {
            historyJson = objectMapper.writeValueAsString(history);
        } catch (Exception e) {
            historyJson = "[]";
        }
        String lastConditions = loadLastConditions(sessionId);
        final String url = agentStreamUrl + "?question=" + URLEncoder.encode(q, StandardCharsets.UTF_8)
                + "&history=" + URLEncoder.encode(historyJson, StandardCharsets.UTF_8)
                + (lastConditions == null ? ""
                   : "&lastConditions=" + URLEncoder.encode(lastConditions, StandardCharsets.UTF_8));

        CompletableFuture.runAsync(() -> {
            StringBuilder answer = new StringBuilder();
            String intent = null;
            String conditionsJson = null;
            try {
                HttpClient client = HttpClient.newHttpClient();
                HttpRequest request = HttpRequest.newBuilder(URI.create(url))
                        .timeout(Duration.ofSeconds(240))
                        .GET()
                        .build();
                HttpResponse<java.io.InputStream> resp =
                        client.send(request, HttpResponse.BodyHandlers.ofInputStream());

                try (BufferedReader reader = new BufferedReader(
                        new InputStreamReader(resp.body(), StandardCharsets.UTF_8))) {
                    String line;
                    while ((line = reader.readLine()) != null) {
                        if (!line.startsWith("data:")) {
                            continue;
                        }
                        String payload = line.substring(5).trim();
                        emitter.send(SseEmitter.event().data(payload));
                        // 顺带解析，用于结束后落库
                        try {
                            JsonNode node = objectMapper.readTree(payload);
                            String type = node.path("type").asText();
                            if ("delta".equals(type)) {
                                answer.append(node.path("text").asText());
                            } else if ("meta".equals(type)) {
                                intent = node.path("intent").asText();
                                JsonNode c = node.get("conditions");
                                conditionsJson = (c == null || c.isNull()) ? null : c.toString();
                            }
                        } catch (Exception ignore) {
                            // 解析失败不影响转发
                        }
                    }
                }
                emitter.complete();
            } catch (Exception e) {
                try {
                    emitter.completeWithError(e);
                } catch (Exception ignore) {
                    // 客户端可能已断开
                }
            } finally {
                if (answer.length() > 0) {
                    saveMessage(sessionId, "assistant", answer.toString(), intent, conditionsJson);
                }
            }
        });

        return emitter;
    }

    @Operation(summary = "会话历史", description = "用于前端刷新后恢复对话")
    @GetMapping("/history")
    public Result<List<Map<String, Object>>> history(@RequestParam String sessionKey) {
        ChatSession session = chatSessionMapper.selectOne(
                Wrappers.<ChatSession>lambdaQuery().eq(ChatSession::getSessionKey, sessionKey));
        if (session == null) {
            return Result.ok(List.of());
        }
        List<ChatMessage> list = chatMessageMapper.selectList(
                Wrappers.<ChatMessage>lambdaQuery()
                        .eq(ChatMessage::getSessionId, session.getId())
                        .orderByDesc(ChatMessage::getId)
                        .last("LIMIT 40"));
        java.util.Collections.reverse(list);
        List<Map<String, Object>> out = new java.util.ArrayList<>();
        for (ChatMessage m : list) {
            Map<String, Object> item = new java.util.LinkedHashMap<>();
            item.put("role", m.getSpeaker());
            item.put("content", m.getContent());
            item.put("intent", m.getIntent());
            out.add(item);
        }
        return Result.ok(out);
    }

    /* ---------------- 内部方法 ---------------- */

    /** 取最近 3 轮对话（6 条），作为多轮上下文传给智能体 */
    private List<Map<String, String>> loadHistory(Long sessionId) {
        List<ChatMessage> list = chatMessageMapper.selectList(
                Wrappers.<ChatMessage>lambdaQuery()
                        .eq(ChatMessage::getSessionId, sessionId)
                        .orderByDesc(ChatMessage::getId)
                        .last("LIMIT 6"));
        java.util.Collections.reverse(list);
        return list.stream()
                .map(m -> Map.of("role", m.getSpeaker(), "content", m.getContent()))
                .toList();
    }

    private String checkQuestion(String question) {
        String q = question == null ? "" : question.trim();
        if (q.isEmpty()) {
            throw new BizException(400, "问题不能为空");
        }
        if (q.length() > 200) {
            throw new BizException(400, "问题太长，请精简到 200 字以内");
        }
        return q;
    }

    private String checkKey(String key) {
        String k = (key == null || key.isBlank()) ? "guest" : key.trim();
        return k.length() > 64 ? k.substring(0, 64) : k;
    }

    private Long ensureSession(String key) {
        ChatSession session = chatSessionMapper.selectOne(
                Wrappers.<ChatSession>lambdaQuery().eq(ChatSession::getSessionKey, key));
        if (session == null) {
            session = new ChatSession();
            session.setSessionKey(key);
            // 登录用户前端传 u{userId}，这里解析出来挂到会话上，便于按账号看历史
            if (key.matches("u\\d+")) {
                session.setUserId(Long.valueOf(key.substring(1)));
            }
            chatSessionMapper.insert(session);
        }
        return session.getId();
    }

    private void saveMessage(Long sessionId, String speaker, String content, String intent, String conditions) {
        ChatMessage msg = new ChatMessage();
        msg.setSessionId(sessionId);
        msg.setSpeaker(speaker);
        msg.setContent(content);
        msg.setIntent(intent);
        msg.setConditions(conditions);
        chatMessageMapper.insert(msg);
    }

    /** 取最近一条带检索条件的助手消息，供下一轮指代复用 */
    private String loadLastConditions(Long sessionId) {
        ChatMessage last = chatMessageMapper.selectOne(
                Wrappers.<ChatMessage>lambdaQuery()
                        .eq(ChatMessage::getSessionId, sessionId)
                        .eq(ChatMessage::getSpeaker, "assistant")
                        .isNotNull(ChatMessage::getConditions)
                        .orderByDesc(ChatMessage::getId)
                        .last("LIMIT 1"));
        return last == null ? null : last.getConditions();
    }

    private String toJson(Object obj) {
        try {
            return obj == null ? null : objectMapper.writeValueAsString(obj);
        } catch (Exception e) {
            return null;
        }
    }
}
