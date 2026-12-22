import subprocess, re
edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
p = subprocess.run([edge, "--headless=new", "--disable-gpu", "--virtual-time-budget=20000",
                    "--dump-dom", "http://localhost:8080/map?siteId=10"],
                   capture_output=True, text=True, encoding="utf-8", errors="ignore", timeout=120)
html = p.stdout
print("DOM 长度", len(html))
for m in re.finditer(r'<div class="amap-info-content"[^>]*>', html):
    print("节点:", m.group(0)[:300])
idx = html.find('amap-info-content')
if idx > 0:
    print("片段:", html[idx-200:idx+400].replace(chr(10), " ")[:600])