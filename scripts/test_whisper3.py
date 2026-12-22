# -*- coding: utf-8 -*-
import asyncio, os, time
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"
import edge_tts
from faster_whisper import WhisperModel

PROMPT = "以下是关于洛阳博物馆文物的提问，可能涉及朝代、唐三彩、青铜器、玉器、佛教造像、石刻、出土地等术语。"
model = WhisperModel("base", device="cpu", compute_type="int8",
                     download_root=r"D:\毕业设计\build\models\whisper")

QS = ["偃师出土了哪些文物？", "母鼓铜方罍是什么年代的？", "和丝绸之路有关的文物", "介绍一下石辟邪"]
for i, q in enumerate(QS):
    mp3 = r"D:\毕业设计\build\asr_%d.mp3" % i
    async def gen():
        await edge_tts.Communicate(q, "zh-CN-XiaoxiaoNeural").save(mp3)
    asyncio.run(gen())
    t0 = time.time()
    segs, _ = model.transcribe(mp3, language="zh", beam_size=5, vad_filter=True, initial_prompt=PROMPT)
    text = "".join(s.text for s in segs).strip()
    print("%-24s -> %-26s %.1fs" % (q, text, time.time()-t0))