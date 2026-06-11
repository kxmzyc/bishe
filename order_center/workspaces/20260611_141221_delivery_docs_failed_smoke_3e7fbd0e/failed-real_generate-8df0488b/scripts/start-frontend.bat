@echo off
chcp 65001 >nul
echo 此交付包不是可运行源码包。
echo 原因：订单状态为 failed；流水线状态为 failed: factory output generation failed；backend/ 目录；backend/src/main/resources/application.yml；backend/src/main/resources/db/init-db.sql；frontend/ 目录
echo 请把这个窗口截图发给交付方确认。
pause
exit /b 1
