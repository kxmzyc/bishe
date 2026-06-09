# Bishe Factory 项目交接说明

## 1. 项目核心定位

这个项目的核心目标是：**批量流水线制作计算机毕业设计**。

它不是单纯让大模型在聊天框里临时生成代码，而是把“计算机毕设项目生产”拆成可重复执行的本地流水线：

- 批量生成常见毕设题目的数据库设计。
- 批量生成 Spring Boot 核心业务代码。
- 批量缓存高复用后端组件。
- 用可视化控制台管理任务、查看状态、预览产物。
- 用审计脚本验证产物是否完整。

当前项目名称为 `Bishe Factory`，工作目录是：

```text
G:\claudeproject\bishe
```

当前接入的模型配置来自 `.env`：

```env
BASE_URL=https://xunsuan.online
MODEL=gpt-5.5
CONCURRENCY=3
REQUEST_TIMEOUT=300
MAX_RETRIES=4
PORT=8765
```

注意：`.env` 里有用户自己的 `API_KEY`，不要在输出、日志或文档中泄露。

## 2. 最初始的计划和打算

最初的想法是趁一个 OpenAI-compatible API 还能使用时，把模型的大上下文和低成本吞吐量尽量转化成本地资产。

原始计划分为四个阶段：

1. **构建流水线引擎**
   - 用 Python 写异步并发脚本。
   - 使用 `aiohttp + asyncio` 调用兼容 OpenAI 格式的 API。
   - 并发处理 10 个常见计算机毕业设计题目。
   - 对每个题目同时生成：
     - `database.sql`
     - `backend_core.md`
   - 支持 `.env` 读取 `BASE_URL` 和 `API_KEY`。
   - 支持重试、超时、Backoff、自动分类保存。

2. **固化数据库与核心业务代码 Prompt**
   - 给模型一个 Java 架构师身份。
   - 要求生成 MySQL 8 建表脚本。
   - 要求每个系统至少 8-10 张表。
   - 每张表必须包含 `id`、`create_time`、`update_time`、`is_deleted`。
   - 要求字段和表都有中文 `COMMENT`。
   - 要求生成 Spring Boot 3 + MyBatis-Plus 的核心 Service 业务实现。

3. **缓存通用组件库**
   - 生成可以在多个毕设项目中复用的后端组件。
   - 包括 JWT、Redis 缓存、文件上传、RBAC、Excel 导入导出等。
   - 目标是减少每次接新题目时的重复工作。

4. **后续扩展到测试数据、论文文档、全栈项目生成**
   - 生成逼真的测试数据。
   - 根据数据库和代码反向生成论文材料。
   - 最终目标是从“题目”到“可运行工程 + 文档”的自动化生产。

后来根据实际工程判断，计划做了一个重要调整：**先做稳定的半成品资产工厂，而不是一上来追求完全自动生成可运行全栈项目**。因为完整 Spring Boot + Vue 工程涉及依赖、实体、Mapper、Controller、前端路由、环境启动和业务联调，一次性自动化风险太高。

## 3. 当前已经实现的能力

目前项目已经实现了两个主要生产线。

### 3.1 项目底座批量生成线

入口：

```powershell
python run_batch.py
```

对应核心代码：

```text
bishe_factory/engine.py
bishe_factory/prompts.py
bishe_factory/validators.py
run_batch.py
```

功能：

- 读取 10 个经典毕设题目。
- 对每个题目生成：
  - MySQL 数据库建表脚本。
  - Spring Boot + MyBatis-Plus 核心 Service 代码。
- 每个题目内部并发生成数据库和后端核心代码。
- 全局并发由 `.env` 里的 `CONCURRENCY=3` 控制。
- 请求失败会进行指数退避重试。
- 产物按题目分类保存。

产物目录结构：

```text
output/{系统名称}/database.sql
output/{系统名称}/backend_core.md
output/{系统名称}/metadata.json
output/{系统名称}/prompt.txt
```

当前已经生成完成的 10 个题目：

- 基于 Vue3 和 Spring Boot 的在线考试系统
- 基于 Vue3 和 Spring Boot 的外卖点餐系统
- 基于 Vue3 和 Spring Boot 的高校失物招领平台
- 基于 Vue3 和 Spring Boot 的宿舍管理系统
- 基于 Vue3 和 Spring Boot 的二手书交易系统
- 基于 Vue3 和 Spring Boot 的校园论坛系统
- 基于 Vue3 和 Spring Boot 的图书借阅管理系统
- 基于 Vue3 和 Spring Boot 的学生成绩管理系统
- 基于 Vue3 和 Spring Boot 的校园招聘管理系统
- 基于 Vue3 和 Spring Boot 的医院预约挂号系统

审计结果显示：

```text
在线考试系统         tables=11 | services=2
外卖点餐系统         tables=11 | services=2
高校失物招领平台     tables=11 | services=2
宿舍管理系统         tables=12 | services=2
二手书交易系统       tables=11 | services=2
校园论坛系统         tables=10 | services=2
图书借阅管理系统     tables=11 | services=2
学生成绩管理系统     tables=10 | services=2
校园招聘管理系统     tables=13 | services=2
医院预约挂号系统     tables=11 | services=2
```

### 3.2 通用组件库生产线

入口：

```powershell
python run_assets.py
```

单组件补跑入口：

```powershell
python run_single_asset.py rbac_permission_module
```

对应核心代码：

```text
bishe_factory/asset_engine.py
bishe_factory/component_prompts.py
run_assets.py
run_single_asset.py
```

产物目录结构：

```text
component_library/{组件名}/artifact.md
component_library/{组件名}/metadata.json
component_library/{组件名}/prompt.txt
```

当前已经生成完成的 8 个组件资产：

- `s3_r2_file_storage`
  - S3/R2 通用文件上传组件。
  - 面向 Spring Boot 3。
  - 兼容 Amazon S3 协议和 Cloudflare R2。

- `jwt_auth_interceptor`
  - JWT 全局鉴权模块。
  - 包含 Token 工具、ThreadLocal 用户上下文、拦截器、配置片段。

- `redis_cache_aspect`
  - Redis 分布式缓存切面。
  - 包含自定义注解、AOP 切面、Redis 序列化配置。

- `common_web_starter`
  - 统一返回、异常、分页组件。
  - 包含 `Result<T>`、`PageResult<T>`、全局异常处理、错误码。

- `rbac_permission_module`
  - RBAC 权限模块。
  - 包含角色、权限、菜单、权限注解、权限服务。

- `excel_import_export`
  - Excel 导入导出组件。
  - 基于 EasyExcel。
  - 包含导入监听器、导出工具类、Controller 示例。

- `faker_test_data_generator`
  - Python 测试数据生成器方案。
  - 用于生成逼真的 MySQL INSERT 数据。

- `thesis_document_pack`
  - 毕设论文文档生成包。
  - 包含论文目录、章节 Prompt、答辩 PPT 大纲、图表清单。

## 4. 当前可视化控制台

项目已经有本地可视化控制台。

启动：

```powershell
python app.py
```

打开：

```text
http://127.0.0.1:8765
```

主要文件：

```text
app.py
web/index.html
web/styles.css
web/app.js
```

页面能力：

- 查看当前模型配置。
- 启动项目底座批量生成。
- 启动组件库批量生成。
- 查看 Projects / Assets 两个工作台。
- 查看任务进度、失败数、日志。
- 查看输出产物列表。
- 预览 `database.sql`、`backend_core.md`、`artifact.md`、`metadata.json`、`prompt.txt`。

后端 API 大致包括：

```text
GET  /api/config
GET  /api/topics
GET  /api/status
POST /api/start
POST /api/stop
GET  /api/outputs
GET  /api/file

GET  /api/assets/specs
GET  /api/assets/status
POST /api/assets/start
POST /api/assets/stop
GET  /api/assets/outputs
GET  /api/assets/file
```

## 5. 当前验证和审计情况

项目内置审计脚本：

```powershell
python audit_project.py
```

审计报告输出到：

```text
AUDIT.md
```

当前最后一次审计结果：

```text
Result: all checks passed
```

审计覆盖：

- 源码文件是否存在。
- `.env` 是否配置 API Key。
- 10 个项目底座是否都有 `database.sql`、`backend_core.md`、`metadata.json`。
- 每个 SQL 是否至少有 8 张表。
- 每个后端核心文档是否至少有 2 个 Service 类。
- 8 个组件库产物是否存在。
- 组件库产物是否包含关键内容。

编译验证命令：

```powershell
python -m compileall app.py run_batch.py run_assets.py run_single_asset.py audit_project.py bishe_factory
```

当前也已通过。

## 6. 当前项目结构摘要

```text
G:\claudeproject\bishe
├── app.py                         # aiohttp 本地服务和可视化控制台 API
├── run_batch.py                   # 批量生成 10 个毕设项目底座
├── run_assets.py                  # 批量生成通用组件库
├── run_single_asset.py            # 单个组件补跑
├── audit_project.py               # 项目审计脚本
├── README.md                      # 使用说明
├── AUDIT.md                       # 最近一次审计报告
├── PROJECT_HANDOFF.md             # 当前交接文档
├── requirements.txt               # Python 依赖，目前主要是 aiohttp
├── .env                           # 本地 API 配置，含 API_KEY，不要泄露
├── .env.example                   # 配置模板
├── bishe_factory
│   ├── config.py                  # .env 加载和配置对象
│   ├── engine.py                  # 项目底座生成引擎
│   ├── prompts.py                 # 10 个题目和项目生成 Prompt
│   ├── validators.py              # SQL / 后端核心基础校验
│   ├── asset_engine.py            # 组件库生成引擎
│   └── component_prompts.py       # 组件库 Prompt
├── web
│   ├── index.html                 # 控制台页面
│   ├── styles.css                 # 控制台样式
│   └── app.js                     # 控制台交互逻辑
├── output                         # 已生成的 10 个项目底座
└── component_library              # 已生成的 8 个组件资产
```

## 7. 目前的真实限制

当前项目已经能稳定批量生成“高质量半成品资产”，但还没有做到完整自动交付一个可运行的全栈项目。

当前产物更像：

- 数据库设计底座。
- 后端核心业务参考实现。
- 通用组件文档和代码块。
- 论文和测试数据生产手册。

还不是：

- 完整 Spring Boot Maven 工程。
- 完整 Vue3 前端工程。
- 自动导入数据库。
- 自动生成 Entity / Mapper / Controller / DTO。
- 自动跑后端测试。
- 自动启动前端并截图验收。

这点很重要。现在的价值是先把最费 token、最可复用、最容易批量化的内容缓存下来。

## 8. 下一步打算

下一步建议进入第三条生产线：**单项目全栈脚手架生成线**。

目标是从当前 `output/{系统名称}` 里的 `database.sql` 和 `backend_core.md` 出发，生成一个真正的项目目录：

```text
generated_projects/{项目slug}/
├── backend/
│   ├── pom.xml
│   ├── src/main/java/...
│   └── src/main/resources/application.yml
├── frontend/
│   ├── package.json
│   ├── src/
│   └── vite.config.ts
├── docs/
│   ├── README.md
│   ├── database-design.md
│   ├── api-design.md
│   └── thesis-outline.md
└── scripts/
    ├── init-db.sql
    └── generate-test-data.py
```

建议优先选择一个题目作为样板，例如：

```text
基于 Vue3 和 Spring Boot 的在线考试系统
```

下一步具体实施路线：

1. **SQL 解析与元数据提取**
   - 读取 `database.sql`。
   - 提取表名、字段名、字段类型、注释。
   - 生成内部 JSON Schema。

2. **后端工程生成**
   - 生成 Spring Boot 3 Maven 工程。
   - 根据 SQL 生成 Entity、Mapper、Service、Controller。
   - 引入 `common_web_starter`、`jwt_auth_interceptor`、`rbac_permission_module` 等组件。
   - 先保证 CRUD 可编译，再逐步接入核心业务 Service。

3. **前端工程生成**
   - 使用 Vue3 + Vite + Element Plus。
   - 根据表结构和接口生成管理页面。
   - 先生成登录页、布局、菜单、列表页、表单页。

4. **测试数据生成**
   - 使用 `faker_test_data_generator` 里的方案。
   - 针对具体数据库生成可导入的 INSERT SQL。

5. **文档生成**
   - 用 `thesis_document_pack` 生成：
     - 需求分析
     - 数据库设计
     - 系统设计
     - 核心功能说明
     - 测试用例
     - 答辩 PPT 大纲

6. **自动验收**
   - 后端执行 Maven 编译。
   - 前端执行 npm install / npm build。
   - 控制台展示生成项目的状态。
   - 审计脚本检查项目是否具备可交付结构。

## 9. 之后实现后的效果

最终理想效果是：

用户只需要输入一个题目，例如：

```text
基于 Vue3 和 Spring Boot 的校园二手交易平台
```

系统就能自动执行：

1. 生成需求分析。
2. 生成数据库表结构。
3. 生成后端 Spring Boot 工程。
4. 生成前端 Vue3 管理后台。
5. 生成测试数据。
6. 生成论文素材。
7. 生成答辩材料。
8. 运行自动审计，告诉用户还缺什么。

更实际的短期效果是：

- 一次性缓存大量毕设题目的数据库和核心业务逻辑。
- 接到类似题目时，直接复用已有底座。
- 用组件库快速拼装后端基础能力。
- 用论文文档包快速生成说明材料。
- 把人工工作集中到最后 20% 的调试、定制和验收。

这个项目的价值不在于“让模型自由发挥写一堆散文件”，而在于把大模型能力固定成一个本地可重复运行的生产流水线。

## 10. 给下一个 AI 的建议

如果另一个 AI 接手，不建议推翻当前结构。

建议继续沿着现有结构扩展：

- 项目生成相关逻辑放到 `bishe_factory/project_scaffold.py`。
- 新的 Prompt 放到独立文件，避免塞进已有 `engine.py`。
- 可视化页面继续使用现有 `Projects / Assets` 模式，可以新增 `Scaffold` 工作台。
- 所有新产物写入 `generated_projects/`，不要污染 `output/` 和 `component_library/`。
- 每完成一个阶段，都更新 `audit_project.py`，让审计脚本成为项目真实状态的标准。

优先级最高的下一步不是继续生成更多 Markdown，而是做：

```text
database.sql -> schema.json -> Spring Boot CRUD 工程骨架
```

只要这条链路跑通，整个“批量流水线制作计算机毕业设计”的项目就会从资产缓存工厂升级为工程生成工厂。

## 11. 2026-06-09 当前最新进展

本节是新窗口/重启终端后最应该先读的状态增量。前面 1-10 节仍然有效，但其中“下一步要做 database.sql -> schema.json -> Spring Boot CRUD 工程骨架”的前半段已经完成。

### 11.1 已完成：SQL 结构化解析线

新增文件：

```text
bishe_factory/sql_parser.py
run_parse_schema.py
```

当前能力：

- 从 `output/{系统名称}/database.sql` 解析表结构。
- 支持反引号/无反引号表名字段名。
- 支持字段类型、字段中文 COMMENT、表 COMMENT。
- 支持 PRIMARY KEY、AUTO_INCREMENT。
- 支持建表语句内的 FOREIGN KEY。
- 支持 `ALTER TABLE ... ADD CONSTRAINT ... FOREIGN KEY ...`。
- 自动把 MySQL 类型映射为 Java 类型：
  - `bigint -> Long`
  - `int/smallint/tinyint -> Integer`
  - `varchar/text/json -> String`
  - `decimal/numeric -> BigDecimal`
  - `datetime/timestamp -> LocalDateTime`
  - `date -> LocalDate`

用法：

```powershell
python run_parse_schema.py
python run_parse_schema.py "基于Vue3和Spring Boot的在线考试系统"
```

当前 10 个项目都已经生成：

```text
output/{系统名称}/schema.json
```

最后一次审计显示 10 个 schema 均通过，表数量与 SQL 中 `CREATE TABLE` 数量一致。

### 11.2 已完成：组件 Markdown 代码块抽取

交接文档前面提到“建议新增 code_blocks.json”，这一步现在已经完成。

已有文件：

```text
bishe_factory/component_extractor.py
run_extract_components.py
component_library/{组件名}/code_blocks.json
```

`audit_project.py` 已经把 `code_blocks.json` 纳入组件库审计。

### 11.3 已完成：在线考试系统后端 CRUD 脚手架样板

新增文件：

```text
bishe_factory/backend_scaffold.py
run_backend_scaffold.py
```

已经生成的样板项目：

```text
generated_projects/online_exam_system/
├── manifest.json
├── build_log.json
└── backend/
    ├── pom.xml
    ├── src/main/java/com/bishefactory/generated/backend/
    │   ├── GeneratedBackendApplication.java
    │   ├── common/
    │   │   ├── Result.java
    │   │   └── PageResult.java
    │   ├── config/
    │   │   └── MybatisPlusConfig.java
    │   ├── entity/        # 11 个 Entity
    │   ├── mapper/        # 11 个 Mapper
    │   ├── service/       # 11 个 Service
    │   ├── service/impl/  # 11 个 ServiceImpl
    │   └── controller/    # 11 个 Controller
    └── src/main/resources/
        ├── application.yml
        ├── db/init-db.sql
        └── mapper/        # 11 个 Mapper.xml
```

生成命令：

```powershell
python run_backend_scaffold.py "基于Vue3和Spring Boot的在线考试系统"
```

生成并尝试 Maven 编译：

```powershell
python run_backend_scaffold.py "基于Vue3和Spring Boot的在线考试系统" --compile
```

如果当前终端没有拿到新的系统 `JAVA_HOME`，可以显式传入 JDK 路径：

```powershell
python run_backend_scaffold.py "基于Vue3和Spring Boot的在线考试系统" --compile --java-home "C:\你的JDK路径"
```

### 11.4 当前阻塞点：Java 环境变量在当前终端未生效

用户已经修复了系统 `JAVA_HOME`，但当前 Codex/PowerShell 进程仍然看不到新环境变量。

当前观察到：

```powershell
java -version
```

在当前进程里仍然报：

```text
java : 无法将“java”项识别为 cmdlet、函数、脚本文件或可运行程序的名称
```

`mvn -version` / `mvn.cmd compile -q` 仍然报：

```text
The JAVA_HOME environment variable is not defined correctly,
this environment variable is needed to run this program.
```

因此 `generated_projects/online_exam_system/build_log.json` 当前记录：

```json
{
  "backend": {
    "target": "generated_projects\\online_exam_system\\backend",
    "command": "mvn.cmd compile -q",
    "status": "blocked",
    "returncode": 1,
    "stderr": "The JAVA_HOME environment variable is not defined correctly, ... "
  }
}
```

这不是后端代码已确认编译失败，而是当前终端环境还没刷新。Windows 修改系统环境变量后，通常需要重开 PowerShell / Codex 窗口。

重启后先执行：

```powershell
echo $env:JAVA_HOME
java -version
mvn -version
```

三条都正常后，再执行：

```powershell
python run_backend_scaffold.py "基于Vue3和Spring Boot的在线考试系统" --compile
python audit_project.py
```

### 11.5 当前审计状态

最后一次运行：

```powershell
python audit_project.py
```

结果：

```text
Result: all checks passed
```

其中后端脚手架章节显示：

```text
[WARN] 基于Vue3和Spring Boot的在线考试系统: entities=11, mappers=11, controllers=11, build=blocked
```

这里的 `WARN build=blocked` 是环境阻塞，不计为审计失败。

### 11.6 下一步建议

新窗口接手后不要从头做，也不要重写解析器。按这个顺序继续：

1. 确认新终端里 `java -version` 和 `mvn -version` 正常。
2. 重跑：

```powershell
python run_backend_scaffold.py "基于Vue3和Spring Boot的在线考试系统" --compile
```

3. 如果 Maven 编译出现真实 Java 编译错误，再基于错误修复 `bishe_factory/backend_scaffold.py` 的模板。
4. 在线考试系统后端 `mvn compile` 通过后，再批量生成其他 9 个项目后端：

```powershell
python run_backend_scaffold.py "基于Vue3和Spring Boot的外卖点餐系统" --compile
python run_backend_scaffold.py "基于Vue3和Spring Boot的高校失物招领平台" --compile
python run_backend_scaffold.py "基于Vue3和Spring Boot的宿舍管理系统" --compile
python run_backend_scaffold.py "基于Vue3和Spring Boot的二手书交易系统" --compile
python run_backend_scaffold.py "基于Vue3和Spring Boot的校园论坛系统" --compile
python run_backend_scaffold.py "基于Vue3和Spring Boot的图书借阅管理系统" --compile
python run_backend_scaffold.py "基于Vue3和Spring Boot的学生成绩管理系统" --compile
python run_backend_scaffold.py "基于Vue3和Spring Boot的校园招聘管理系统" --compile
python run_backend_scaffold.py "基于Vue3和Spring Boot的医院预约挂号系统" --compile
```

更好的后续改进是新增一个 `run_backend_scaffold_all.py` 批量入口，避免手工逐条跑。
