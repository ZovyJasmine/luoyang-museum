p = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum\controller\AgentController.java"
s = open(p, encoding="utf-8").read()

# 1) 非流式：payload 加 lastConditions
old = """        Map<String, Object> payload = new java.util.HashMap<>();
        payload.put("question", question);
        payload.put("history", history);"""
new = """        Map<String, Object> payload = new java.util.HashMap<>();
        payload.put("question", question);
        payload.put("history", history);
        String lastConditions = loadLastConditions(sessionId);
        if (lastConditions != null) {
            payload.put("lastConditions", lastConditions);
        }"""
assert old in s
s = s.replace(old, new, 1)

# 2) 流式：声明 conditionsJson + URL 带 lastConditions
old2 = """        String historyJson;
        try {
            historyJson = objectMapper.writeValueAsString(history);
        } catch (Exception e) {
            historyJson = "[]";
        }
        String url = agentStreamUrl + "?question=" + URLEncoder.encode(q, StandardCharsets.UTF_8)
                + "&history=" + URLEncoder.encode(historyJson, StandardCharsets.UTF_8);"""
new2 = """        String historyJson;
        try {
            historyJson = objectMapper.writeValueAsString(history);
        } catch (Exception e) {
            historyJson = "[]";
        }
        String lastConditions = loadLastConditions(sessionId);
        String url = agentStreamUrl + "?question=" + URLEncoder.encode(q, StandardCharsets.UTF_8)
                + "&history=" + URLEncoder.encode(historyJson, StandardCharsets.UTF_8);
        if (lastConditions != null) {
            url += "&lastConditions=" + URLEncoder.encode(lastConditions, StandardCharsets.UTF_8);
        }"""
assert old2 in s
s = s.replace(old2, new2, 1)

# 3) 流式：声明 conditionsJson 变量
s = s.replace("            StringBuilder answer = new StringBuilder();\n            String intent = null;",
              "            StringBuilder answer = new StringBuilder();\n            String intent = null;\n            String conditionsJson = null;", 1)

# 4) 流式：meta 解析 conditions
old4 = """                            } else if ("meta".equals(type)) {
                                intent = node.path("intent").asText();
                            }"""
new4 = """                            } else if ("meta".equals(type)) {
                                intent = node.path("intent").asText();
                                JsonNode c = node.get("conditions");
                                conditionsJson = (c == null || c.isNull()) ? null : c.toString();
                            }"""
assert old4 in s
s = s.replace(old4, new4, 1)

open(p, "w", encoding="utf-8", newline="").write(s)
print("lastConditions 与 conditionsJson 已接入")