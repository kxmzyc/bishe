@echo off
chcp 65001 >nul
cd /d "%~dp0..\frontend"
if errorlevel 1 (echo 无法进入 frontend 目录 & pause & exit /b 1)
if not exist "package.json" (echo frontend\package.json 不存在，无法启动前端 & pause & exit /b 1)
echo 正在安装 frontend 依赖（首次运行会比较慢）...
npm install
if errorlevel 1 (
  echo npm install 失败。请检查 Node.js/npm 和网络。
  pause
  exit /b 1
)
echo 正在启动 frontend（前端，负责浏览器页面）...
npm run dev
if errorlevel 1 (
  echo 前端启动失败。请查看上方报错，并对照 docs\06-常见问题排查.md。
) else (
  echo 前端命令已结束。
)
pause
