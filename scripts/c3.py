p = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum\controller\AgentController.java"
s = open(p, encoding="utf-8").read()

# saveMessage 签名与内部
old = """    private void saveMessage(Long sessionId, String speaker, String content, String intent) {
        ChatMessage msg = new ChatMessage();
        msg.setSessionId(sessionId);
        msg.setSpeaker(speaker);
        msg.setContent(content);
        msg.setIntent(intent);
        chatMessageMapper.insert(msg);
    }"""
new = """    private void saveMessage(Long sessionId, String speaker, String content, String intent, String conditions) {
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
    }"""
assert old in s
s = s.replace(old, new, 1)

# 用户消息调用（2 处）
s = s.replace('saveMessage(sessionId, "user", question, null);', 'saveMessage(sessionId, "user", question, null, null);')
s = s.replace('saveMessage(sessionId, "user", q, null);', 'saveMessage(sessionId, "user", q, null, null);')

# 非流式 assistant
s = s.replace('saveMessage(sessionId, "assistant", answer, String.valueOf(data.get("intent")));',
              'saveMessage(sessionId, "assistant", answer, String.valueOf(data.get("intent")), toJson(data.get("conditions")));')

# 流式 assistant
s = s.replace('saveMessage(sessionId, "assistant", answer.toString(), intent);',
              'saveMessage(sessionId, "assistant", answer.toString(), intent, conditionsJson);')

open(p, "w", encoding="utf-8", newline="").write(s)
print("saveMessage 已支持 conditions")