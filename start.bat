@echo off
chcp 65001 >nul
cd /d "%~dp0"
title 记忆卡
where node >nul 2>nul
if %errorlevel%==0 (
  echo 正在启动记忆卡服务器（Node.js）…
  start "" http://127.0.0.1:8000/
  node server.js
  goto :end
)
where py >nul 2>nul
if %errorlevel%==0 (
  echo 正在启动记忆卡服务器（Python）…
  start "" http://127.0.0.1:8000/
  py -3 server.py
  goto :end
)
where python >nul 2>nul
if %errorlevel%==0 (
  echo 正在启动记忆卡服务器（Python）…
  start "" http://127.0.0.1:8000/
  python server.py
  goto :end
)
echo [提示] 未找到 Node.js 或 Python。
echo 你仍然可以双击 index.html 直接使用（仅本机浏览器）。
echo 手机访问需要安装 Node.js（https://nodejs.org）或 Python 后重试。
pause
:end
