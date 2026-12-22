import os
B = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum"
def w(rel, s):
    p = os.path.join(B, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("写入", rel)

w(r"entity\ChatSession.java", """package com.luoyang.museum.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

/** 智能体会话，按浏览器生成的 sessionKey 归并。 */
@Data
@TableName("chat_session")
public class ChatSession {

    @TableId(type = IdType.AUTO)
    private Long id;

    private String sessionKey;

    private LocalDateTime createTime;

    private LocalDateTime updateTime;
}
""")

w(r"entity\ChatMessage.java", """package com.luoyang.museum.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

/** 智能体的一条消息。speaker：user / assistant。 */
@Data
@TableName("chat_message")
public class ChatMessage {

    @TableId(type = IdType.AUTO)
    private Long id;

    private Long sessionId;

    private String speaker;

    private String content;

    /** 识别出的意图，用户消息为空 */
    private String intent;

    private LocalDateTime createTime;
}
""")

w(r"mapper\ChatSessionMapper.java", """package com.luoyang.museum.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.luoyang.museum.entity.ChatSession;

public interface ChatSessionMapper extends BaseMapper<ChatSession> {
}
""")

w(r"mapper\ChatMessageMapper.java", """package com.luoyang.museum.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.luoyang.museum.entity.ChatMessage;

public interface ChatMessageMapper extends BaseMapper<ChatMessage> {
}
""")

w(r"controller\AgentController.java", """package com.luoyang.museum.controller;

import com.baomidou.mybatisplus.core.toolkit.Wrappers;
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
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.client.RestTemplate;

import java.util.Map;

/**
 * 智能体接口。
 *
 * 前端只访问本服务；这里把问题转发给本机 Python 智能体服务（8081），
 * 同时把一问一答写入 chat_session / chat_message，便于了解用户关心哪些文物。
 */
@Tag(name = "智能体", description = "文物导览问答")
@RestController
@RequestMapping("/api/agent")
@RequiredArgsConstructor
public class AgentController {

    private final ChatSessionMapper chatSessionMapper;
    private final ChatMessageMapper chatMessageMapper;
    private final RestTemplate restTemplate = new RestTemplate();

    @Value("${app.ai.agent-url:http://127.0.0.1:8081/agent/chat}")
    private String agentUrl;

    @Operation(summary = "向讲解员提问")
    @PostMapping("/chat")
    @SuppressWarnings("unchecked")
    public Result<Map<String, Object>> chat(@RequestBody Map<String, String> body) {
        String question = body.getOrDefault("question", "").trim();
        if (question.isEmpty()) {
            throw new BizException(400, "问题不能为空");
        }
        if (question.length() > 200) {
            throw new BizException(400, "问题太长，请精简到 200 字以内");
        }
        String key = body.getOrDefault("sessionKey", "guest");
        if (key.length() > 64) {
            key = key.substring(0, 64);
        }

        ChatSession session = chatSessionMapper.selectOne(
                Wrappers.<ChatSession>lambdaQuery().eq(ChatSession::getSessionKey, key));
        if (session == null) {
            session = new ChatSession();
            session.setSessionKey(key);
            chatSessionMapper.insert(session);
        }

        ChatMessage userMsg = new ChatMessage();
        userMsg.setSessionId(session.getId());
        userMsg.setSpeaker("user");
        userMsg.setContent(question);
        chatMessageMapper.insert(userMsg);

        Map<?, ?> resp;
        try {
            resp = restTemplate.postForObject(agentUrl, Map.of("question", question), Map.class);
        } catch (Exception e) {
            throw new BizException(503, "智能体服务未启动，请先运行 ai-service");
        }
        if (resp == null || !"200".equals(String.valueOf(resp.get("code")))) {
            throw new BizException(500, "智能体暂时无法回答，请稍后再试");
        }

        Map<String, Object> data = (Map<String, Object>) resp.get("data");
        String answer = String.valueOf(data.getOrDefault("answer", ""));

        ChatMessage botMsg = new ChatMessage();
        botMsg.setSessionId(session.getId());
        botMsg.setSpeaker("assistant");
        botMsg.setContent(answer);
        botMsg.setIntent(String.valueOf(data.get("intent")));
        chatMessageMapper.insert(botMsg);

        return Result.ok(data);
    }
}
""")