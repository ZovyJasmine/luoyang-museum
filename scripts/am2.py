p = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum\controller\AgentController.java"
s = open(p, encoding="utf-8").read()

old = "        String historyJson = objectMapper.writeValueAsString(history);"
new = """        String historyJson;
        try {
            historyJson = objectMapper.writeValueAsString(history);
        } catch (Exception e) {
            historyJson = "[]";
        }"""
assert old in s
s = s.replace(old, new, 1)

# 加 loadHistory 方法与历史接口
if "loadHistory" not in s.split("private Long ensureSession")[0]:
    method = '''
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

'''
    marker = "    private String checkQuestion(String question) {"
    assert marker in s
    s = s.replace(marker, method + marker, 1)

    api = '''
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

'''
    marker2 = "    /* ---------------- 内部方法 ---------------- */"
    assert marker2 in s
    s = s.replace(marker2, api + marker2, 1)

    if "import java.util.List;" not in s:
        s = s.replace("import java.util.Map;", "import java.util.List;\nimport java.util.Map;", 1)

    open(p, "w", encoding="utf-8", newline="").write(s)
    print("loadHistory 与 /history 接口已加入")