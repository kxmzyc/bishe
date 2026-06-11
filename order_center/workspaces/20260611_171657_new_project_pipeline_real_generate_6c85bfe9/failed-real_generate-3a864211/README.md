# cs2电竞管理系统

重要：本包不是可运行源码包。请不要按正常项目启动。原因：订单状态为 failed；流水线状态为 failed: factory output generation failed；backend/ 目录；backend/src/main/resources/application.yml；backend/src/main/resources/db/init-db.sql；frontend/ 目录。此包主要用于交付方排查或说明生成失败原因。

这是一个 Windows 客户交付包。它包含项目源码、启动脚本、数据库 SQL、构建记录和交付验收清单。

## 快速入口

- 第一次打开请先看：`00-先看我-启动说明.md`
- 环境检查脚本：`scripts/check-env.bat`
- 后端启动脚本：`scripts/start-backend.bat`
- 前端启动脚本：`scripts/start-frontend.bat`
- 构建审计记录：`docs/BUILD_AND_AUDIT_REPORT.md`
- 订单可读信息：`docs/ORDER_INFO_READABLE.md`

## 目录概览

- `backend/`: Spring Boot backend 源码。
- `frontend/`: Vue 3 frontend 源码。
- `backend/src/main/resources/db/`: database SQL 文件。
- `docs/`: 面向客户的中文操作文档。
- `scripts/`: Windows `.bat` 辅助脚本。

交付包不包含 `node_modules/`、`target/`、`dist/` 等本机缓存目录，首次运行需要按文档安装依赖。
