# -*- coding: utf-8 -*-
import json, time, urllib.request

def chat(messages, fmt=None, think=False, timeout=180):
    body = {
        'model': 'qwen3:4b',
        'messages': messages,
        'stream': False,
        'think': think,
        'options': {'temperature': 0.2, 'num_predict': 300}
    }
    if fmt:
        body['format'] = fmt
    req = urllib.request.Request('http://127.0.0.1:11434/api/chat',
                                 data=json.dumps(body).encode('utf-8'),
                                 headers={'Content-Type': 'application/json'})
    t0 = time.time()
    r = json.loads(urllib.request.urlopen(req, timeout=timeout).read().decode('utf-8'))
    return r['message']['content'], time.time() - t0, r

# 1) 普通对话
print('=== 测试 1：普通中文对话 ===')
txt, dt, raw = chat([{'role':'user','content':'用两句话介绍一下洛阳博物馆。'}])
print('耗时 %.1fs' % dt)
print(txt[:300])
print('eval_count=%s' % raw.get('eval_count'), 'tokens/s=%.1f' % (raw.get('eval_count',0)/max(raw.get('eval_duration',1)/1e9,0.001)))

# 2) JSON 意图识别
print('\n=== 测试 2：JSON 意图识别 ===')
schema = {
  'type':'object',
  'properties': {
    'intent': {'type':'string','enum':['query_relic','relic_detail','query_site','chat']},
    'dynasty': {'type':['string','null']},
    'category': {'type':['string','null']},
    'keyword': {'type':['string','null']},
    'answer': {'type':['string','null']}
  },
  'required':['intent','dynasty','category','keyword','answer']
}
sys = '你是洛阳博物馆的导览助手。把用户问题转成 JSON。意图：query_relic=按条件查文物；relic_detail=问某件文物；query_site=按出土地查；chat=闲聊。dynasty 只能是：夏、商、西周、春秋、战国、秦、汉、西汉、东汉、曹魏、西晋、北朝、北魏、隋、唐、宋、金、元、明、清。category 只能是：青铜器、陶器、瓷器、玉器、佛教造像、石刻。'
for q in ['唐代有哪些唐三彩？', '母鼓铜方罍是什么年代的？', '偃师出土了哪些文物？', '你好']:
    out, dt, _ = chat([{'role':'system','content':sys},{'role':'user','content':q}], fmt=schema)
    try:
        j = json.loads(out)
        print('OK %.1fs | %-22s -> %s' % (dt, q, {k:v for k,v in j.items() if v}))
    except Exception as e:
        print('FAIL %.1fs | %s -> %s' % (dt, q, out[:120]))