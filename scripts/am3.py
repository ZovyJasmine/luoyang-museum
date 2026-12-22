p = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum\controller\AgentController.java"
s = open(p, encoding="utf-8").read()

if "private List<Map<String, String>> loadHistory" not in s:
    method = ("    /** 取最近 3 轮对话（6 条），作为多轮上下文传给智能体 */" + chr(10) +
              "    private List<Map<String, String>> loadHistory(Long sessionId) {" + chr(10) +
              "        List<ChatMessage> list = chatMessageMapper.selectList(" + chr(10) +
              "                Wrappers.<ChatMessage>lambdaQuery()" + chr(10) +
              "                        .eq(ChatMessage::getSessionId, sessionId)" + chr(10) +
              "                        .orderByDesc(ChatMessage::getId)" + chr(10) +
              "                        .last(\"LIMIT 6\"));" + chr(10) +
              "        java.util.Collections.reverse(list);" + chr(10) +
              "        return list.stream()" + chr(10) +
              "                .map(m -> Map.of(\"role\", m.getSpeaker(), \"content\", m.getContent()))" + chr(10) +
              "                .toList();" + chr(10) +
              "    }" + chr(10) + chr(10))
    marker = "    private String checkQuestion(String question) {"
    assert marker in s
    s = s.replace(marker, method + marker, 1)
    print("loadHistory 已加入")

if '@GetMapping("/history")' not in s:
    api = ("    @Operation(summary = \"会话历史\", description = \"用于前端刷新后恢复对话\")" + chr(10) +
           "    @GetMapping(\"/history\")" + chr(10) +
           "    public Result<List<Map<String, Object>>> history(@RequestParam String sessionKey) {" + chr(10) +
           "        ChatSession session = chatSessionMapper.selectOne(" + chr(10) +
           "                Wrappers.<ChatSession>lambdaQuery().eq(ChatSession::getSessionKey, sessionKey));" + chr(10) +
           "        if (session == null) {" + chr(10) +
           "            return Result.ok(List.of());" + chr(10) +
           "        }" + chr(10) +
           "        List<ChatMessage> list = chatMessageMapper.selectList(" + chr(10) +
           "                Wrappers.<ChatMessage>lambdaQuery()" + chr(10) +
           "                        .eq(ChatMessage::getSessionId, session.getId())" + chr(10) +
           "                        .orderByDesc(ChatMessage::getId)" + chr(10) +
           "                        .last(\"LIMIT 40\"));" + chr(10) +
           "        java.util.Collections.reverse(list);" + chr(10) +
           "        List<Map<String, Object>> out = new java.util.ArrayList<>();" + chr(10) +
           "        for (ChatMessage m : list) {" + chr(10) +
           "            Map<String, Object> item = new java.util.LinkedHashMap<>();" + chr(10) +
           "            item.put(\"role\", m.getSpeaker());" + chr(10) +
           "            item.put(\"content\", m.getContent());" + chr(10) +
           "            item.put(\"intent\", m.getIntent());" + chr(10) +
           "            out.add(item);" + chr(10) +
           "        }" + chr(10) +
           "        return Result.ok(out);" + chr(10) +
           "    }" + chr(10) + chr(10))
    marker2 = "    /* ---------------- 内部方法 ---------------- */"
    assert marker2 in s
    s = s.replace(marker2, api + marker2, 1)
    print("/history 已加入")

if "import java.util.List;" not in s:
    s = s.replace("import java.util.Map;", "import java.util.List;" + chr(10) + "import java.util.Map;", 1)
    print("import List 已加")

open(p, "w", encoding="utf-8", newline="").write(s)