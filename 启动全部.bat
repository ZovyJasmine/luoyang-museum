@echo off
chcp 65001 >nul
title 洛阳博物馆文物展示平台

echo ============================================
echo   洛阳博物馆 . 文物展示平台
echo ============================================
echo.
echo [0/3] 检查本地大模型服务 Ollama...
tasklist /FI "IMAGENAME eq ollama.exe" 2>nul | find /I "ollama.exe" >nul
if errorlevel 1 (
  echo   正在启动 Ollama...
  start "Ollama" "%LOCALAPPDATA%\Programs\Ollama\ollama app.exe"
  timeout /t 6 >nul
) else (
  echo   Ollama 已在运行
)

echo [1/3] 启动后端服务 8080（含前端页面、接口、图片、语音、智能体转发）...
cd /d D:\毕业设计\backend
start "博物馆后端 8080" "C:\Program Files\Java\jdk-21.0.10\bin\java.exe" -jar target\museum-1.0.0.jar

echo [2/3] 启动拍照识别与智能体服务 8081...
cd /d D:\毕业设计\ai-service
set PYTHONPATH=D:\毕业设计\.pylibs
start "文物识别 8081" D:\Anaconda\python.exe -X utf8 app.py

echo [3/3] 等待服务就绪（约 20 秒）...
timeout /t 20 >nul
start "" http://localhost:8080
echo.
echo 前台： http://localhost:8080
echo 后台： http://localhost:8080/admin/login
echo 助手： 右下角「问」按钮
echo.
echo 各服务在独立窗口运行，关闭窗口即停止对应服务。
pause
