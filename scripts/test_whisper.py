# -*- coding: utf-8 -*-
import asyncio, os, time
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"
import edge_tts
from faster_whisper import WhisperModel

TEXT = "唐代有哪些唐三彩？"
mp3 = r"D:\毕业设计\build\asr_test.mp3"

async def gen():
    c = edge_tts.Communicate(TEXT, "zh-CN-XiaoxiaoNeural")
    await c.save(mp3)
asyncio.run(gen())
print("测试音频:", os.path.getsize(mp3) // 1024, "KB")

t0 = time.time()
model = WhisperModel("base", device="cpu", compute_type="int8",
                     download_root=r"D:\毕业设计\build\models\whisper")
segments, info = model.transcribe(mp3, language="zh", beam_size=5, vad_filter=True)
text = "".join(s.text for s in segments).strip()
print("转写结果: %r" % text)
print("原文:     %r" % TEXT)
print("耗时 %.1fs" % (time.time() - t0))