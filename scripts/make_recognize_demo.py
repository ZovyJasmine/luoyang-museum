# -*- coding: utf-8 -*-
html = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>拍照识别 · 洛阳博物馆</title>
<style>
  body{margin:0;background:#f6f1e7;font-family:"Microsoft YaHei",sans-serif;color:#2f2f2f}
  .wrap{max-width:880px;margin:0 auto;padding:26px 18px 60px}
  h1{font-size:20px;color:#7a1c1c;margin:0 0 4px}
  .sub{font-size:13px;color:#8a8378;margin-bottom:18px}
  .drop{border:2px dashed #d3c8b6;border-radius:12px;background:#fffdf8;padding:34px 18px;text-align:center;cursor:pointer;transition:.2s}
  .drop:hover,.drop.over{border-color:#a83232;background:#fdf7ee}
  .drop .big{font-size:15px;color:#5b5348;margin-bottom:6px}
  .drop .sm{font-size:12px;color:#9b9184}
  .row{display:flex;gap:10px;margin-top:12px;flex-wrap:wrap}
  .btn{padding:9px 16px;border-radius:7px;border:1px solid #a83232;background:#a83232;color:#fff;font-size:13px;cursor:pointer}
  .btn.ghost{background:#fff;color:#a83232}
  .btn:disabled{opacity:.5;cursor:not-allowed}
  #preview{margin-top:16px;display:none;text-align:center}
  #preview img{max-width:100%;max-height:320px;border-radius:10px;box-shadow:0 4px 16px rgba(0,0,0,.12)}
  .status{margin-top:14px;font-size:13px;color:#8a8378}
  .results{margin-top:18px}
  .card{display:flex;gap:12px;align-items:center;background:#fff;border-radius:10px;padding:12px 14px;margin-bottom:10px;box-shadow:0 1px 5px rgba(0,0,0,.07)}
  .card .no{width:24px;height:24px;flex:none;border-radius:50%;background:#f0e7d8;color:#8a6a3a;font-size:12px;display:flex;align-items:center;justify-content:center}
  .card img{width:64px;height:64px;object-fit:cover;border-radius:6px;background:#f3efe6;flex:none}
  .card .info{flex:1;min-width:0}
  .card b{font-size:15px}
  .card .bar{height:6px;border-radius:3px;background:#eee;margin-top:7px;overflow:hidden}
  .card .bar i{display:block;height:100%;background:linear-gradient(90deg,#a83232,#d4735e)}
  .card .pct{font-size:12px;color:#8a8378;margin-top:4px}
  .card.top{outline:2px solid #a83232}
  video{max-width:100%;border-radius:10px;margin-top:10px;display:none}
</style>
</head>
<body>
<div class="wrap">
  <h1>拍照识别文物</h1>
  <div class="sub">上传或拍摄一件馆藏文物，系统会给出最相似的 5 件（CLIP 视觉特征比对）</div>

  <div class="drop" id="drop">
    <div class="big">点击选择图片，或把图片拖到这里</div>
    <div class="sm">支持 jpg / png，单张不超过 10MB</div>
  </div>
  <input type="file" id="file" accept="image/*" style="display:none">
  <div class="row">
    <button class="btn ghost" id="camBtn">用摄像头拍一张</button>
    <button class="btn" id="go" disabled>开始识别</button>
  </div>
  <video id="video" autoplay playsinline></video>
  <div id="preview"><img id="pimg" alt=""></div>
  <div class="status" id="status"></div>
  <div class="results" id="results"></div>
</div>
<script>
const API = 'http://localhost:8080';
const fileInput = document.getElementById('file');
const drop = document.getElementById('drop');
const preview = document.getElementById('preview');
const pimg = document.getElementById('pimg');
const go = document.getElementById('go');
const statusEl = document.getElementById('status');
const results = document.getElementById('results');
const video = document.getElementById('video');
let picked = null, stream = null;

drop.onclick = () => fileInput.click();
fileInput.onchange = e => setFile(e.target.files[0]);
drop.addEventListener('dragover', e => { e.preventDefault(); drop.classList.add('over'); });
drop.addEventListener('dragleave', () => drop.classList.remove('over'));
drop.addEventListener('drop', e => {
  e.preventDefault(); drop.classList.remove('over');
  if (e.dataTransfer.files[0]) setFile(e.dataTransfer.files[0]);
});

function setFile(f){
  if (!f) return;
  picked = f;
  pimg.src = URL.createObjectURL(f);
  preview.style.display = 'block';
  go.disabled = false;
  results.innerHTML = '';
  statusEl.textContent = '';
}

document.getElementById('camBtn').onclick = async () => {
  try{
    if (stream) { stream.getTracks().forEach(t=>t.stop()); stream=null; video.style.display='none'; return; }
    stream = await navigator.mediaDevices.getUserMedia({video:{facingMode:'environment'}});
    video.srcObject = stream; video.style.display = 'block';
    statusEl.textContent = '摄像头已打开，点「拍下这张」拍照';
    const btn = document.getElementById('camBtn');
    btn.textContent = '拍下这张';
    btn.onclick = () => {
      const c = document.createElement('canvas');
      c.width = video.videoWidth; c.height = video.videoHeight;
      c.getContext('2d').drawImage(video,0,0);
      c.toBlob(b => {
        setFile(new File([b],'camera.jpg',{type:'image/jpeg'}));
        stream.getTracks().forEach(t=>t.stop()); stream=null; video.style.display='none';
        btn.textContent='用摄像头拍一张'; btn.onclick=null; location.reload();
      }, 'image/jpeg', .92);
    };
  }catch(e){ statusEl.textContent = '无法打开摄像头：' + e.message; }
};

go.onclick = async () => {
  if (!picked) return;
  go.disabled = true; statusEl.textContent = '识别中…';
  const fd = new FormData(); fd.append('file', picked);
  try{
    const r = await fetch(API + '/api/recognize', {method:'POST', body:fd});
    const j = await r.json();
    if (j.code !== 200) throw new Error(j.msg || '识别失败');
    statusEl.textContent = '识别完成，共 ' + j.data.length + ' 个候选';
    results.innerHTML = j.data.map((x,i)=>{
      const pct = Math.max(0, Math.min(100, Math.round(x.score*100)));
      return `<div class="card ${i===0?'top':''}">
        <div class="no">${i+1}</div>
        ${x.coverUrl?`<img src="${API}${x.coverUrl}" alt="">`:''}
        <div class="info"><b>${x.name}</b>
          <div class="bar"><i style="width:${pct}%"></i></div>
          <div class="pct">相似度 ${pct}%</div></div>
      </div>`;
    }).join('');
  }catch(e){
    statusEl.textContent = '失败：' + e.message + '（请确认后端和 ai-service 都在运行）';
  }finally{ go.disabled = false; }
};
</script>
</body></html>'''
open(r'D:\毕业设计\build\mapdemo\recognize.html','w',encoding='utf-8').write(html)
print('识别演示页已生成')