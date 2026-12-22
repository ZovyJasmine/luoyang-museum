p = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum\controller\AgentController.java"
s = open(p, encoding="utf-8").read()

# 1) 非流式：查历史并传参
old = """        Long sessionId = ensureSession(key);
        saveMessage(sessionId, "user", question, null);

        Map<?, ?> resp;
        try {
            resp = restTemplate.postForObject(agentUrl, Map.of("question", question), Map.class);"""
new = """        Long sessionId = ensureSession(key);
        List<Map<String, String>> history = loadHistory(sessionId);
        saveMessage(sessionId, "user", question, null);

        Map<String, Object> payload = new java.util.HashMap<>();
        payload.put("question", question);
        payload.put("history", history);

        Map<?, ?> resp;
        try {
            resp = restTemplate.postForObject(agentUrl, payload, Map.class);"""
assert old in s
s = s.replace(old, new, 1)

# 2) 流式：URL 带 history
old2 = """        Long sessionId = ensureSession(key);
        saveMessage(sessionId, "user", q, null);

        SseEmitter emitter = new SseEmitter(300_000L);
        String url = agentStreamUrl + "?question=" + URLEncoder.encode(q, StandardCharsets.UTF_8);"""
new2 = """        Long sessionId = ensureSession(key);
        List<Map<String, String>> history = loadHistory(sessionId);
        saveMessage(sessionId, "user", q, null);

        SseEmitter emitter = new SseEmitter(300_000L);
        String historyJson = objectMapper.writeValueAsString(history);
        String url = agentStreamUrl + "?question=" + URLEncoder.encode(q, StandardCharsets.UTF_8)
                + "&history=" + URLEncoder.encode(historyJson, StandardCharsets.UTF_8);"""
assert old2 in s
s = s.replace(old2, new2, 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("两个接口已传历史")