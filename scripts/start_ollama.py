import os, subprocess, time
exe = os.path.join(os.environ['LOCALAPPDATA'], 'Programs', 'Ollama', 'ollama.exe')
env = dict(os.environ)
env['OLLAMA_MODELS'] = r'D:\毕业设计\build\ollama-models'
env['OLLAMA_HOST'] = '127.0.0.1:11434'
log = open(r'D:\毕业设计\build\ollama-serve.log', 'w', encoding='utf-8')
p = subprocess.Popen([exe, 'serve'], env=env, stdout=log, stderr=subprocess.STDOUT,
                     creationflags=0x00000008 | 0x00000200)
print('ollama serve pid', p.pid)
time.sleep(8)