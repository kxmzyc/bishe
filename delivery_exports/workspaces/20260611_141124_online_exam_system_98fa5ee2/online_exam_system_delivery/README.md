# 在线考试管理系统

本包是可运行源码包。请按本文档顺序完成 Windows 环境准备、数据库导入、backend 启动、frontend 启动。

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
