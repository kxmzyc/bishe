# Bishe Factory

本地计算机毕设批量生成流水线。它用 `aiohttp + asyncio` 并发调用 OpenAI-compatible API，并提供一个本地可视化控制台。

## 快速开始

Windows PowerShell 如果中文显示乱码，先执行：

```powershell
chcp 65001
```

1. 安装依赖：

```powershell
pip install -r requirements.txt
```

2. 复制配置：

```powershell
Copy-Item .env.example .env
```

3. 编辑 `.env`，填入你的 `API_KEY`。当前默认配置已经按你的要求写好：

```env
BASE_URL=https://xunsuan.online
MODEL=gpt-5.5
CONCURRENCY=3
```

4. 启动控制台：

```powershell
python app.py
```

打开：

```text
http://127.0.0.1:8765
```

## 产物结构

每个题目会生成：

```text
output/{系统名称}/database.sql
output/{系统名称}/backend_core.md
output/{系统名称}/metadata.json
output/{系统名称}/prompt.txt
```

## 当前第一批题目

- 在线考试系统
- 外卖点餐系统
- 高校失物招领平台
- 宿舍管理系统
- 二手书交易系统
- 校园论坛系统
- 图书借阅管理系统
- 学生成绩管理系统
- 校园招聘管理系统
- 医院预约挂号系统

## 验收点

- 全局并发由 `CONCURRENCY` 控制，默认 `3`。
- 每个题目会同时触发数据库和后端核心代码两个任务。
- 请求失败会按指数退避重试。
- 页面可查看运行状态、日志、输出目录和文件预览。

## 组件库生产线

除了 10 个项目底座，还可以批量生成通用组件资产：

```powershell
python run_assets.py
```

产物会写入：

```text
component_library/{组件名}/artifact.md
component_library/{组件名}/metadata.json
component_library/{组件名}/prompt.txt
```

当前组件包括：

- S3/R2 通用文件上传组件
- JWT 全局鉴权模块
- Redis 分布式缓存切面
- 统一返回与异常分页组件
- RBAC 权限模块
- Excel 导入导出组件
- 测试数据生成器
- 毕设论文文档生成包

## 项目审计

生成完成后运行：

```powershell
python audit_project.py
```

审计报告会写入 `AUDIT.md`。
