# -*- coding: utf-8 -*-
import os, subprocess, time
exe = r'D:\毕业设计\build\OllamaSetup.exe'
models = r'D:\毕业设计\build\ollama-models'
os.makedirs(models, exist_ok=True)
env = dict(os.environ)
env['OLLAMA_MODELS'] = models
t0 = time.time()
p = subprocess.run([exe, '/S'], env=env, timeout=600,
                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
print('安装退出码', p.returncode, '耗时 %.0f 秒' % (time.time()-t0))