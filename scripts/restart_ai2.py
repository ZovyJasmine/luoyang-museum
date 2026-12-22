import os, subprocess, sys, time, json, urllib.request
# 杀掉占用 8081 的进程
import socket
try:
    out = subprocess.run(['netstat','-ano','-p','TCP'], capture_output=True, encoding='utf-8', errors='ignore').stdout
    pids = set()
    for line in out.splitlines():
        if ':8081' in line and 'LISTENING' in line:
            pids.add(line.split()[-1])
    for pid in pids:
        subprocess.run(['taskkill','/F','/PID',pid], capture_output=True)
        print('killed', pid)
except Exception as e:
    print('kill err', e)
time.sleep(3)
env = dict(os.environ)
env['PYTHONPATH'] = r'D:\毕业设计\.pylibs'
env['PYTHONIOENCODING'] = 'utf-8'
log = open(r'D:\毕业设计\build\ai-service.log','w',encoding='utf-8')
p = subprocess.Popen([sys.executable,'-X','utf8','app.py'], cwd=r'D:\毕业设计\ai-service',
                     stdout=log, stderr=subprocess.STDOUT, env=env,
                     creationflags=0x00000008 | 0x00000200)
print('new pid', p.pid)
time.sleep(12)
h = json.loads(urllib.request.urlopen('http://127.0.0.1:8081/health', timeout=10).read().decode())
print('health', h['code'], h['data']['items'])