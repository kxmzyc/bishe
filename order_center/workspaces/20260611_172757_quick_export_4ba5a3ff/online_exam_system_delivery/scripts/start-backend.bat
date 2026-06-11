@echo off
chcp 65001 >nul
cd /d "%~dp0..\backend"
if errorlevel 1 (echo 无法进入 backend 目录 & pause & exit /b 1)
if not exist "pom.xml" (echo backend\pom.xml 不存在，无法启动后端 & pause & exit /b 1)
echo 正在启动 backend（后端，负责数据和业务接口）...
echo 如果数据库密码不是 application.yml 中的默认值，请先修改 application.yml。
mvn spring-boot:run
if errorlevel 1 (
  echo 后端启动失败。请查看上方报错，并对照 docs\06-常见问题排查.md。
) else (
  echo 后端命令已结束。
)
pause
