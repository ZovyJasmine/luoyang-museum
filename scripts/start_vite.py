import os, subprocess
log = open(r'D:\毕业设计\build\vite.log','w',encoding='utf-8')
env = dict(os.environ)
env['BROWSER'] = 'none'
p = subprocess.Popen(['cmd','/c','npm run dev'],
                     cwd=r'D:\毕业设计\frontend',
                     stdout=log, stderr=subprocess.STDOUT, env=env,
                     creationflags=0x00000008 | 0x00000200)
print('started pid', p.pid)