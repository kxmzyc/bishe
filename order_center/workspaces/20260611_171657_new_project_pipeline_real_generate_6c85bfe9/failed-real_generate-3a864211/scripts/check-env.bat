@echo off
chcp 65001 >nul
echo ===== Windows 环境检查 =====
echo.
echo [1/4] Java / JDK 17
where java
if errorlevel 1 (echo [缺失] 没有在 PATH 中找到 java) else (java -version)
echo.
echo [2/4] Maven
where mvn
if errorlevel 1 (echo [缺失] 没有在 PATH 中找到 mvn) else (mvn -version)
echo.
echo [3/4] Node.js
where node
if errorlevel 1 (echo [缺失] 没有在 PATH 中找到 node) else (node --version)
echo.
echo [4/4] npm
where npm
if errorlevel 1 (echo [缺失] 没有在 PATH 中找到 npm) else (npm --version)
echo.
echo 如果上面有 [缺失]，请先按 docs\01-电脑环境准备-Windows.md 配置。
pause
