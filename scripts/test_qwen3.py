# -*- coding: utf-8 -*-
import json, time, urllib.request

SCHEMA = {
  'type':'object',
  'properties': {
    'intent': {'type':'string','enum':['search','detail','site','chat']},
    'dynasty': {'type':'string'},
    'category': {'type':'string'},
    'keyword': {'type':'string'}
  },
  'required':['intent','dynasty','category','keyword']
}

SYS = '''你是洛阳博物馆的文物检索助手。把用户问题转成检索条件 JSON，不要解释。

intent 取值：
- search：按朝代、分类或关键词找一批文物
- detail：问某一件具体文物的情况
- site：按出土地/遗址找文物
- chat：打招呼，或与文物无关

dynasty 只能从下面选一个，没有就填空字符串：
夏 商 西周 春秋 战国 秦 汉 西汉 东汉 曹魏 西晋 北朝 北魏 隋 唐 宋 金 元 明 清

category 只能从下面选一个，没有就填空字符串：
青铜器 陶器 瓷器 玉器 佛教造像 石刻

领域常识：
- 唐三彩是陶器，不是瓷器
- 玉蝉、玉龙、玉璧、玉璋、玉戈、玛瑙器都属于玉器
- 佛面像、菩萨像、弥勒像属于佛教造像
- 瓦当、画像砖、石虎、石辟邪、石经属于石刻

示例：
问：唐代有哪些唐三彩？
答：{"intent":"search","dynasty":"唐","category":"陶器","keyword":"三彩"}
问：商代青铜器有哪些？
答：{"intent":"search","dynasty":"商","category":"青铜器","keyword":""}
问：母鼓铜方罍是什么年代的？
答：{"intent":"detail","dynasty":"","category":"","keyword":"母鼓铜方罍"}
问：偃师出土了哪些文物？
答：{"intent":"site","dynasty":"","category":"","keyword":"偃师"}
问：你好
答：{"intent":"chat","dynasty":"","category":"","keyword":""}
'''

def ask(q, timeout=150):
    body = {
        'model':'qwen3:4b',
        'messages':[{'role':'system','content':SYS},{'role':'user','content':q}],
        'stream':False, 'think':False, 'format':SCHEMA,
        'options':{'temperature':0.1,'num_predict':120}
    }
    req = urllib.request.Request('http://127.0.0.1:11434/api/chat',
        data=json.dumps(body).encode('utf-8'), headers={'Content-Type':'application/json'})
    t0=time.time()
    r = json.loads(urllib.request.urlopen(req, timeout=timeout).read().decode('utf-8'))
    return r['message']['content'], time.time()-t0

QS = [
 ('唐代有哪些唐三彩？','search','唐','陶器'),
 ('商代的青铜器有哪些？','search','商','青铜器'),
 ('战国时期的玉器','search','战国','玉器'),
 ('北魏的佛教造像','search','北魏','佛教造像'),
 ('有没有关于玉龙的文物？','search','','玉器'),
 ('汉代出土的陶器','search','汉','陶器'),
 ('母鼓铜方罍是什么年代的？','detail','',''),
 ('石辟邪在哪出土的？','detail','',''),
 ('正始石经是什么？','detail','',''),
 ('白玉杯有多高？','detail','',''),
 ('偃师出土了哪些文物？','site','',''),
 ('安菩夫妇墓出土了什么？','site','',''),
 ('出土地在孟津的文物','site','',''),
 ('二里头遗址出土了什么？','site','',''),
 ('你好','chat','',''),
 ('你能做什么？','chat','',''),
]
ok=0; times=[]
for q,ei,ed,ec in QS:
    try:
        out, dt = ask(q)
        j = json.loads(out)
        times.append(dt)
        good = (j['intent']==ei) and (ed=='' or j['dynasty']==ed) and (ec=='' or j['category']==ec)
        ok += int(good)
        print('%s %4.1fs | %-20s -> %-7s dyn=%-4s cat=%-6s kw=%s' %
              ('OK ' if good else 'BAD', dt, q, j['intent'], j['dynasty'], j['category'], j['keyword']))
    except Exception as e:
        print('ERR      | %-20s -> %s' % (q, str(e)[:70]))
if times:
    print('\n准确率 %d/%d = %.0f%% | 平均 %.1f 秒' % (ok, len(QS), ok/len(QS)*100, sum(times)/len(times)))