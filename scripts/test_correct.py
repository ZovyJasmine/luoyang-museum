# -*- coding: utf-8 -*-
import json, os, time
from difflib import SequenceMatcher
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"
from faster_whisper import WhisperModel

meta = json.load(open(r"D:\毕业设计\build\models\bge-small-zh\relic_index.json", encoding="utf-8"))
VOCAB = [m["name"] for m in meta] + ["偃师", "孟津", "伊川", "洛宁", "二里头", "安菩", "丝绸之路", "唐三彩"]

def fuzzy_correct(text, vocab, min_len=3, threshold=0.6):
    for w in sorted(vocab, key=len, reverse=True):
        n = len(w)
        if n < min_len:
            continue
        best = None
        for i in range(len(text) - n + 1):
            seg = text[i:i + n]
            if seg == w:
                continue
            r = SequenceMatcher(None, seg, w).ratio()
            if r >= threshold and (best is None or r > best[0]):
                best = (r, i)
        if best:
            text = text[:best[1]] + w + text[best[1] + n:]
    return text

PROMPT = "以下是关于洛阳博物馆文物的提问，可能涉及朝代、唐三彩、青铜器、玉器、佛教造像、石刻、出土地等术语。"
model = WhisperModel(r"D:\毕业设计\build\models\whisper-small", device="cpu", compute_type="int8")

QS = [("asr_test.mp3", "唐代有哪些唐三彩"), ("asr_0.mp3", "偃师出土了哪些文物"),
      ("asr_1.mp3", "母鼓铜方罍是什么年代的"), ("asr_2.mp3", "和丝绸之路有关的文物"),
      ("asr_3.mp3", "介绍一下石辟邪")]
for f, expect in QS:
    path = os.path.join(r"D:\毕业设计\build", f)
    segs, _ = model.transcribe(path, language="zh", beam_size=5, vad_filter=True, initial_prompt=PROMPT)
    raw = "".join(s.text for s in segs).strip()
    fixed = fuzzy_correct(raw, VOCAB)
    print("%-22s | 原始 %-22s | 纠错 %s" % (expect, raw, fixed))