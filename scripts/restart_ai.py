import os, subprocess, sys
env = dict(os.environ)
env['PYTHONPATH'] = r'D:\毕业设计\.pylibs'
env['PYTHONIOENCODING'] = 'utf-8'
log = open(r'D:\毕业设计\build\ai-service.log','w',encoding='utf-8')
p = subprocess.Popen([sys.executable,'-X','utf8','app.py'], cwd=r'D:\毕业设计\ai-service',
                     stdout=log, stderr=subprocess.STDOUT, env=env,
                     creationflags=0x00000008 | 0x00000200)
print('started pid', p.pid)