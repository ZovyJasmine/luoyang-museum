# -*- coding: utf-8 -*-
import os, time
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"
from faster_whisper import WhisperModel

PROMPT = "以下是关于洛阳博物馆文物的提问，可能涉及朝代、唐三彩、青铜器、玉器、佛教造像、石刻、出土地等术语。"

model = WhisperModel("base", device="cpu", compute_type="int8",
                     download_root=r"D:\毕业设计\build\models\whisper")

for f, expect in [(r"D:\毕业设计\build\asr_test.mp3", "唐代有哪些唐三彩")]:
    t0 = time.time()
    segments, _ = model.transcribe(f, language="zh", beam_size=5, vad_filter=True,
                                   initial_prompt=PROMPT)
    text = "".join(s.text for s in segments).strip()
    print("带提示词: %r (期望 %r) %.1fs" % (text, expect, time.time()-t0))