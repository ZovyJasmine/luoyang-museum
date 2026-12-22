# -*- coding: utf-8 -*-
import os, time
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"
from faster_whisper import WhisperModel

PROMPT = "以下是关于洛阳博物馆文物的提问，可能涉及朝代、唐三彩、青铜器、玉器、佛教造像、石刻、出土地等术语。"
t0 = time.time()
model = WhisperModel(r"D:\毕业设计\build\models\whisper-medium", device="cpu", compute_type="int8")
print("medium load %.1fs" % (time.time()-t0))

QS = [("asr_test.mp3", "唐代有哪些唐三彩"), ("asr_0.mp3", "偃师出土了哪些文物"),
      ("asr_1.mp3", "母鼓铜方罍是什么年代的"), ("asr_2.mp3", "和丝绸之路有关的文物"),
      ("asr_3.mp3", "介绍一下石辟邪")]
for f, expect in QS:
    path = os.path.join(r"D:\毕业设计\build", f)
    t0 = time.time()
    segs, _ = model.transcribe(path, language="zh", beam_size=5, vad_filter=True, initial_prompt=PROMPT)
    text = "".join(s.text for s in segs).strip()
    print("%-20s -> %-22s %.1fs" % (expect, text, time.time()-t0))