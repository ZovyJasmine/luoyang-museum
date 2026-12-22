p = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum\controller\AgentController.java"
s = open(p, encoding="utf-8").read()
old = """        String lastConditions = loadLastConditions(sessionId);
        String url = agentStreamUrl + "?question=" + URLEncoder.encode(q, StandardCharsets.UTF_8)
                + "&history=" + URLEncoder.encode(historyJson, StandardCharsets.UTF_8);
        if (lastConditions != null) {
            url += "&lastConditions=" + URLEncoder.encode(lastConditions, StandardCharsets.UTF_8);
        }"""
new = """        String lastConditions = loadLastConditions(sessionId);
        final String url = agentStreamUrl + "?question=" + URLEncoder.encode(q, StandardCharsets.UTF_8)
                + "&history=" + URLEncoder.encode(historyJson, StandardCharsets.UTF_8)
                + (lastConditions == null ? ""
                   : "&lastConditions=" + URLEncoder.encode(lastConditions, StandardCharsets.UTF_8));"""
assert old in s
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("url 已改为 final 一次性赋值")