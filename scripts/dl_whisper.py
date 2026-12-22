# -*- coding: utf-8 -*-
import os, time
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"
from faster_whisper import WhisperModel

t0 = time.time()
model = WhisperModel("base", device="cpu", compute_type="int8",
                     download_root=r"D:\毕业设计\build\models\whisper")
print("模型加载完成 %.0fs" % (time.time() - t0))