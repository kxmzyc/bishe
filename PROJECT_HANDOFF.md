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

## 12. 2026-06-09 IDEA 接手前最新状态

本节是当前最新状态。新窗口或 IDEA 接手时，优先读本节；第 11 节中“Java 环境变量未生效”“建议新增批量入口”等内容已经被后续工作覆盖。

### 12.1 GitHub 备份状态

当前项目已经初始化 Git，并推送到远程仓库：

```text
https://github.com/kxmzyc/bishe
```

已创建 `.gitignore`，明确排除了：

- `.env`
- `__pycache__/`
- `*.pyc`
- `generated_projects/**/target/`
- `*.class`
- `logs/`
- `.idea/`
- `.vscode/`
- 操作系统临时文件

注意：当前后续新增文件还没有再次提交和推送。不要在未检查 `.env`、`target/`、缓存文件前直接提交。

### 12.2 Phase 2 后端批量脚手架进度

新增批量入口：

```text
run_backend_scaffold_all.py
```

核心生成器仍然是：

```text
bishe_factory/backend_scaffold.py
```

当前已经从 10 个 `output/{项目名}/schema.json` 批量生成了 10 个 Spring Boot 后端骨架：

```text
generated_projects/{slug}/backend/
```

每个后端骨架包含：

- `pom.xml`
- `src/main/java/com/bishefactory/generated/backend/GeneratedBackendApplication.java`
- `common/Result.java`
- `common/PageResult.java`
- `config/MybatisPlusConfig.java`
- `entity/`
- `mapper/`
- `service/`
- `service/impl/`
- `controller/`
- `src/main/resources/application.yml`
- `src/main/resources/db/init-db.sql`
- `src/main/resources/mapper/*.xml`

当前 10 个项目 slug：

```text
online_exam_system
takeout_order_system
lost_found_platform
dormitory_management_system
used_book_trade_system
campus_forum_system
library_borrow_system
student_score_system
campus_recruitment_system
hospital_appointment_system
```

批量生成命令：

```powershell
python run_backend_scaffold_all.py --java-home "C:\Users\kxm\.jdks\graalvm-jdk-17.0.12"
```

汇总文件：

```text
generated_projects/backend_scaffold_summary.json
```

每个项目自己的编译日志：

```text
generated_projects/{slug}/build_log.json
```

### 12.3 当前后端编译状态

重要：当前 10 个项目的后端结构都已经生成并通过审计，但本轮 Codex 沙箱里 Maven 编译被网络/权限阻塞。

当前阻塞错误是：

```text
Could not transfer artifact org.springframework.boot:spring-boot-dependencies:pom:3.2.5
Permission denied: no further information
```

这表示 Maven 在当前沙箱里无法从 Maven Central 下载 Spring Boot BOM。它不是 Java 模板语法错误，也不是业务代码确认编译失败。

在线考试系统曾经在允许 Maven 下载依赖的情况下成功编译过：

```powershell
python run_backend_scaffold.py "基于Vue3和Spring Boot的在线考试系统" --compile --java-home "C:\Users\kxm\.jdks\graalvm-jdk-17.0.12"
```

后续因为按要求不再申请额外权限，批量编译被统一记录为：

```text
build=blocked
```

`bishe_factory/backend_scaffold.py` 已经把 Maven 命令改为：

```text
mvn.cmd clean compile -q
```

并把 Maven 远程依赖传输被拒绝识别为 `blocked`，避免误判为模板失败。

### 12.4 IDEA 接手建议

建议现在转到 IDEA 继续验证 Maven 编译。

优先打开单个后端项目：

```text
G:\claudeproject\bishe\generated_projects\online_exam_system\backend
```

IDEA 中确认：

- Project SDK: `C:\Users\kxm\.jdks\graalvm-jdk-17.0.12`
- Maven 使用本机配置
- 可以访问 Maven Central，或配置国内 Maven 镜像

先在 IDEA Maven 面板执行：

```text
clean compile
```

如果在线考试系统通过，再回到项目根目录执行批量命令：

```powershell
cd G:\claudeproject\bishe
python run_backend_scaffold_all.py --java-home "C:\Users\kxm\.jdks\graalvm-jdk-17.0.12"
python audit_project.py
```

如果 IDEA 或普通 PowerShell 里出现真实 Java 编译错误，再根据错误修复：

```text
bishe_factory/backend_scaffold.py
```

不要只手工修 `generated_projects/{slug}/backend` 下的生成产物。修生成器后重新生成失败项目。

### 12.5 审计系统最新状态

`audit_project.py` 已经更新：

- source 审计包含 `run_backend_scaffold_all.py`
- source 审计包含 `run_frontend_scaffold.py`
- source 审计包含 `bishe_factory/frontend_scaffold.py`
- 后端脚手架审计不再只看在线考试系统，而是扫描：

```text
generated_projects/*/manifest.json
```

最后一次运行：

```powershell
python audit_project.py
```

结果：

```text
Result: all checks passed
```

其中 10 个后端脚手架都能被审计到，结构数量与 schema 表数量一致。当前 build 状态均为 `blocked`，这是 Maven 网络/权限阻塞，不计为审计失败。

### 12.6 Phase 3 前端 Vue3 骨架进度

新增前端生成器：

```text
bishe_factory/frontend_scaffold.py
run_frontend_scaffold.py
```

已经执行：

```powershell
python run_frontend_scaffold.py --all
```

当前已为 10 个项目生成前端空骨架：

```text
generated_projects/{slug}/frontend/
```

每个前端骨架包含：

```text
package.json
index.html
vite.config.ts
tsconfig.json
src/main.ts
src/App.vue
src/router/index.ts
src/api/request.ts
src/api/modules/{table_name}.ts
src/views/DashboardView.vue
src/layouts/.gitkeep
src/styles/base.css
```

技术栈固定为：

```text
Vue 3 + Vite + TypeScript + Element Plus + Axios + Vue Router
```

注意：还没有执行 `npm install`，也没有执行 `npm build`。目前只是 Phase 3 的可扩展空骨架，不是完整 CRUD 前端。

### 12.7 最新离线报告

本轮执行生成了：

```text
OFFLINE_REPORT.md
```

它记录了：

- 10 个后端项目的批量生成和编译状态
- Maven blocked 的具体原因
- 修改过的生成器文件
- `audit_project.py` 最终状态
- Phase 3 前端骨架进度
- 下一步建议

新窗口接手时可以同时阅读：

```text
PROJECT_HANDOFF.md
OFFLINE_REPORT.md
AUDIT.md
generated_projects/backend_scaffold_summary.json
```

### 12.8 当前未完成事项

1. **真实 Maven 批量编译**
   - 当前结构已生成。
   - 需要在 IDEA 或普通 PowerShell 中解决 Maven 远程依赖下载问题后复跑。

2. **若出现真实 Java 编译错误，修复后端生成器**
   - 修复目标优先是 `bishe_factory/backend_scaffold.py`。
   - 修复后重新运行对应项目或全量批量入口。

3. **前端骨架审计**
   - 当前 `audit_project.py` 还没有专门检查 `frontend/package.json`、`vite.config.ts`、`src/main.ts`、API modules 数量。
   - 建议下一步把前端骨架纳入审计。

4. **前端依赖安装和构建**
   - 尚未运行 `npm install`。
   - 尚未运行 `npm run build`。
   - 建议先选 `online_exam_system/frontend` 做单样板验证。

5. **Vue3 CRUD 页面生成**
   - 目前只有 Dashboard 和 API module skeleton。
   - 还没有生成每张表的列表页、表单页、详情页。

6. **Git 提交**
   - 最新新增内容还没提交。
   - 提交前先检查：

```powershell
git status --short
git diff --stat
git check-ignore -v .env
git check-ignore -v generated_projects\online_exam_system\backend\target\classes\application.yml
```

### 12.9 建议的新窗口执行顺序

如果新窗口在 IDEA / 普通 PowerShell 中接手，建议顺序如下：

1. 先验证本机 Java / Maven：

```powershell
java -version
mvn -version
```

2. 在 IDEA 或 PowerShell 中验证在线考试系统：

```powershell
cd G:\claudeproject\bishe\generated_projects\online_exam_system\backend
mvn clean compile
```

3. 如果通过，回到根目录批量跑：

```powershell
cd G:\claudeproject\bishe
python run_backend_scaffold_all.py --java-home "C:\Users\kxm\.jdks\graalvm-jdk-17.0.12"
python audit_project.py
```

4. 如果批量后端全部通过，再做前端单样板：

```powershell
cd G:\claudeproject\bishe\generated_projects\online_exam_system\frontend
npm install
npm run build
```

5. 前端单样板通过后，再考虑：

- 把前端骨架纳入 `audit_project.py`
- 生成表级 CRUD 页面
- 批量验证 10 个前端

### 12.10 不要做的事

- 不要重新生成 `output/` 和 `component_library/`，除非明确需要。
- 不要重写 SQL parser。
- 不要只手改 `generated_projects/{slug}` 来修通用问题。
- 不要把 `.env`、`target/`、`__pycache__/`、`*.class` 提交到 Git。
- 不要在没有看 `OFFLINE_REPORT.md` 和 `AUDIT.md` 前直接推送。

## 13. 2026-06-09 当前最新状态补充

本节是当前窗口接手后基于 `AUDIT.md`、`build_log.json`、`backend_scaffold_summary.json` 和实际审计重新确认的最新状态。前面第 12 节里关于 Maven 网络权限阻塞、前端骨架尚未审计、在线考试前端尚未构建等内容已经被后续进展覆盖，后续接手时以本节和最新 `AUDIT.md` 为准。

### 13.1 后端批量脚手架已经全部编译成功

当前 10 个项目的 Spring Boot 后端脚手架都已经生成并通过 Maven 编译，最新审计显示：

```text
Generated Backend Scaffolds: 10 个项目全部 build=success
```

批量汇总文件：

```text
generated_projects/backend_scaffold_summary.json
```

当前 10 个 slug 仍然是：

```text
online_exam_system
takeout_order_system
lost_found_platform
dormitory_management_system
used_book_trade_system
campus_forum_system
library_borrow_system
student_score_system
campus_recruitment_system
hospital_appointment_system
```

这说明 `database.sql -> schema.json -> Spring Boot CRUD 工程骨架 -> Maven compile` 这条链路已经跑通。后续如果发现后端通用问题，仍然优先修 `bishe_factory/backend_scaffold.py`，不要只手改某一个 `generated_projects/{slug}/backend`。

### 13.2 前端脚手架审计已经纳入 `audit_project.py`

`audit_project.py` 当前已经检查前端脚手架，包括：

- `frontend/package.json`
- `frontend/vite.config.ts`
- `frontend/tsconfig.json`
- `frontend/src/main.ts`
- `frontend/src/App.vue`
- `frontend/src/router/index.ts`
- `frontend/src/api/request.ts`
- `frontend/src/styles/base.css`
- API module 数量
- views 数量
- `frontend_stage`
- `build_log.json` 中的 frontend build 状态

最新审计结果是 `Result: all checks passed`。其中 9 个项目仍是 `stage=skeleton, build=missing`，这是当前阶段允许的 WARN，不是失败。

### 13.3 在线考试系统已经成为完整前端 CRUD 样板

`generated_projects/online_exam_system/frontend` 已经不只是空骨架，而是完成了表级 CRUD 页面生成和构建验证。

当前状态：

```text
frontend_stage=crud
api_modules=11
views=12
frontend build=success
integration=success
crud_smoke=success
```

已生成的表级视图包括：

```text
SysUserView.vue
StudentClassView.vue
SubjectView.vue
QuestionView.vue
QuestionOptionView.vue
ExamPaperView.vue
ExamPaperQuestionView.vue
ExamView.vue
ExamStudentView.vue
ExamRecordView.vue
AnswerRecordView.vue
```

在线考试系统还新增了：

```text
generated_projects/online_exam_system/backend/src/main/resources/db/seed-data.sql
generated_projects/online_exam_system/frontend/package-lock.json
```

`build_log.json` 记录了：

- 后端 Maven 编译成功。
- 前端 `npm run build` 成功。
- 前端 preview 可以代理 `/api` 到后端。
- 后端 `/api/subject?current=1&size=10` 返回 HTTP 200。
- 种子数据插入成功。
- `subject`、`question`、`exam` 三个关键表通过 create/update/detail/delete/list-after-delete 烟测。
- 外键字段在表格中显示标签，在表单中使用 select 加载候选项，提交时仍提交 id 值。

### 13.4 其余 9 个前端仍是 skeleton

除在线考试系统外，其余 9 个项目目前只有前端基础骨架：

```text
package.json
index.html
vite.config.ts
tsconfig.json
src/main.ts
src/App.vue
src/router/index.ts
src/api/request.ts
src/api/modules/{table_name}.ts
src/views/DashboardView.vue
src/styles/base.css
```

这些项目的审计状态目前是：

```text
stage=skeleton
build=missing
views=1
```

下一阶段不是重新做后端，也不是重新生成 `output/`，而是把在线考试系统已经验证过的 CRUD 前端生成能力推广到其他 9 个项目。

### 13.5 当前最应该做的下一步

建议后续按这个顺序继续：

1. 确认 `bishe_factory/frontend_scaffold.py` 中的 CRUD 页面生成逻辑已经足够泛化，不依赖在线考试系统的手写特例。
2. 对其余 9 个项目批量生成 CRUD 前端页面。
3. 对 10 个前端逐个运行 `npm install` 和 `npm run build`，把 build 状态写入各自的 `build_log.json`。
4. 如果前端 build 出错，优先修 `bishe_factory/frontend_scaffold.py`，再重新生成失败项目。
5. 前端全部 build 通过后，再做批量前后端联调和 CRUD 烟测。
6. 再往后才进入登录鉴权、权限菜单、业务流程页面、论文文档和答辩材料生成。

### 13.6 当前提交注意事项

当前工作区包含大量未提交进展，提交前必须确认：

```powershell
git status --short
git check-ignore -v .env
git check-ignore -v generated_projects\online_exam_system\frontend\node_modules
git check-ignore -v generated_projects\online_exam_system\frontend\dist
git check-ignore -v generated_projects\online_exam_system\backend\target
python audit_project.py
```

不要提交 `.env`、`node_modules/`、`dist/`、`target/`、`__pycache__/`。

## 14. 2026-06-09 差异化业务蓝图阶段

为降低后续批量生成项目的同质化风险，当前已经新增一层项目级业务蓝图。这个蓝图不是为了规避检测，而是为了让每个毕设项目在 CRUD 底座之上拥有真实的业务差异、流程差异、论文差异和验收依据。

新增文件：

```text
business_blueprints.json
BUSINESS_BLUEPRINTS.md
```

其中 `business_blueprints.json` 是后续生成器应优先读取的机器可读输入，覆盖 10 个项目，每个项目包含：

- `differentiation_goal`
- `business_flows`
- `non_crud_features`
- `frontend_pages`
- `api_focus`
- `thesis_angles`
- `acceptance_checks`

`BUSINESS_BLUEPRINTS.md` 是人读版说明，解释为什么不能只做模板 CRUD，以及后续实现顺序。

`audit_project.py` 已经把业务蓝图纳入审计：

- 检查两个蓝图文件是否存在。
- 检查 10 个项目 slug 是否完整。
- 检查每个项目是否至少有业务流程、非 CRUD 功能、页面、接口、论文点和验收点。

后续生成差异化功能时，不建议同时铺开 10 个项目。建议继续以 `online_exam_system` 作为样板，先做：

1. Paper composition validation
2. Exam publishing lifecycle
3. Score statistics dashboard

这三个功能跑通后，再把相同方法迁移到其他项目的第一个差异化功能。

## 15. 2026-06-09 Paper composition validation 已完成

本节是当前最新进展。`online_exam_system` 的第一个差异化业务功能已经从后端接口、前端页面到烟测证据跑通。

### 15.1 已新增后端能力

新增文件：

```text
generated_projects/online_exam_system/backend/src/main/java/com/bishefactory/generated/backend/dto/ComposeExamPaperRequest.java
generated_projects/online_exam_system/backend/src/main/java/com/bishefactory/generated/backend/dto/ComposeExamPaperResult.java
```

已修改：

```text
generated_projects/online_exam_system/backend/src/main/java/com/bishefactory/generated/backend/common/Result.java
generated_projects/online_exam_system/backend/src/main/java/com/bishefactory/generated/backend/controller/ExamPaperController.java
generated_projects/online_exam_system/backend/src/main/java/com/bishefactory/generated/backend/service/ExamPaperService.java
generated_projects/online_exam_system/backend/src/main/java/com/bishefactory/generated/backend/service/impl/ExamPaperServiceImpl.java
```

新增接口：

```text
POST /api/exam-paper/compose
```

接口行为：

- 校验题目是否重复。
- 校验题目是否属于同一科目。
- 校验题目分值合计是否等于目标总分。
- 校验题型数量是否符合 `typeQuotas`。
- 校验通过后创建 `exam_paper` 和 `exam_paper_question` 记录。
- 校验失败时返回结构化 `ComposeExamPaperResult`，不创建试卷。

### 15.2 已新增前端页面

新增文件：

```text
generated_projects/online_exam_system/frontend/src/views/PaperComposeView.vue
```

已修改：

```text
generated_projects/online_exam_system/frontend/src/api/modules/exam_paper.ts
generated_projects/online_exam_system/frontend/src/router/index.ts
generated_projects/online_exam_system/frontend/src/App.vue
generated_projects/online_exam_system/frontend/src/styles/base.css
```

新增页面入口：

```text
/paper-compose
```

页面能力：

- 选择科目、教师、目标总分、及格分。
- 设置题型数量要求。
- 从题库选择候选题。
- 调整每道题在试卷中的分值。
- 提交后展示校验通过或失败原因。

### 15.3 验证结果

已执行：

```powershell
cd generated_projects\online_exam_system\backend
mvn.cmd clean compile -q

cd generated_projects\online_exam_system\frontend
npm run build
```

结果：

```text
backend compile=success
frontend build=success
```

烟测证据：

```text
generated_projects/online_exam_system/docs/paper-compose-smoke.json
generated_projects/online_exam_system/build_log.json
```

烟测覆盖：

- `duplicate_question_rejected=true`
- `subject_mismatch_rejected=true`
- `total_score_mismatch_rejected=true`
- `type_quota_mismatch_rejected=true`
- `valid_paper_created=true`

最新审计已纳入 `Business Feature Samples`：

```powershell
python audit_project.py
```

结果：

```text
Result: all checks passed
```

### 15.4 下一步建议

现在 `online_exam_system` 已经有第一个非 CRUD 差异化功能样板。下一步优先继续同一项目的第二个业务功能：

```text
Exam publishing lifecycle
```

建议目标：

- 新增考试发布接口，例如 `POST /api/exam/publish`。
- 校验试卷必须存在且启用。
- 校验考试开始/结束时间合法。
- 校验目标班级或学生不能为空。
- 写入或更新 `exam` 与 `exam_student`。
- 前端新增考试发布向导页面。
- 增加烟测证据并纳入 `audit_project.py`。

暂时仍不建议同时铺开 10 个项目的业务差异化功能。先把 `online_exam_system` 的三段差异化链路跑完整，再迁移方法。

## 16. 2026-06-09 Exam publishing lifecycle 已完成

`online_exam_system` 的第二个差异化业务功能已经完成。当前在线考试样板已经从“组卷校验”继续推进到“考试发布与考生分配”。

### 16.1 已新增后端能力

新增文件：

```text
generated_projects/online_exam_system/backend/src/main/java/com/bishefactory/generated/backend/dto/PublishExamRequest.java
generated_projects/online_exam_system/backend/src/main/java/com/bishefactory/generated/backend/dto/PublishExamResult.java
```

已修改：

```text
generated_projects/online_exam_system/backend/src/main/java/com/bishefactory/generated/backend/controller/ExamController.java
generated_projects/online_exam_system/backend/src/main/java/com/bishefactory/generated/backend/service/ExamService.java
generated_projects/online_exam_system/backend/src/main/java/com/bishefactory/generated/backend/service/impl/ExamServiceImpl.java
```

新增接口：

```text
POST /api/exam/publish
```

接口行为：

- 校验试卷是否存在。
- 校验试卷是否启用。
- 校验考试名称、开始时间、结束时间和考试时长。
- 校验目标班级或目标学生不能为空。
- 校验请求中的重复学生 ID。
- 支持按班级展开学生，也支持单独指定学生。
- 发布成功后创建 `exam`，并批量创建 `exam_student` 分配记录。

### 16.2 已新增前端页面

新增文件：

```text
generated_projects/online_exam_system/frontend/src/views/ExamPublishView.vue
```

已修改：

```text
generated_projects/online_exam_system/frontend/src/api/modules/exam.ts
generated_projects/online_exam_system/frontend/src/router/index.ts
generated_projects/online_exam_system/frontend/src/App.vue
generated_projects/online_exam_system/frontend/src/styles/base.css
```

新增页面入口：

```text
/exam-publish
```

页面能力：

- 选择已启用试卷。
- 设置考试名称、时间窗口、考试时长、提交次数和备注。
- 按班级分配考生。
- 按学生补充分配。
- 展示预计分配人数和发布结果。

### 16.3 验证结果

已执行：

```powershell
cd generated_projects\online_exam_system\backend
mvn.cmd clean compile -q

cd generated_projects\online_exam_system\frontend
npm run build
```

结果：

```text
backend compile=success
frontend build=success
```

烟测证据：

```text
generated_projects/online_exam_system/docs/exam-publish-smoke.json
generated_projects/online_exam_system/build_log.json
```

烟测覆盖：

- `paper_missing_rejected=true`
- `disabled_paper_rejected=true`
- `invalid_time_window_rejected=true`
- `empty_target_rejected=true`
- `duplicate_student_rejected=true`
- `valid_exam_published=true`

最新审计已纳入 `Business Feature Samples`：

```powershell
python audit_project.py
```

结果：

```text
Result: all checks passed
```

### 16.4 下一步建议

现在 `online_exam_system` 已经完成两段连续业务链路：

```text
Paper composition validation -> Exam publishing lifecycle
```

下一步优先做第三个差异化功能：

```text
Score statistics dashboard
```

建议目标：

- 新增统计接口，例如 `GET /api/stat/exam-score`。
- 按考试、科目、班级统计平均分、最高分、及格率、交卷人数。
- 复用现有 `exam_record` 和 `exam_student` 数据。
- 前端新增成绩统计页面。
- 继续新增烟测证据并纳入 `audit_project.py`。

这一步完成后，`online_exam_system` 就拥有三段可讲清楚、可演示、可审计的非 CRUD 业务链路，再考虑迁移方法到其他项目。

## 17. 2026-06-09 Score statistics dashboard 已完成

`online_exam_system` 的第三个差异化业务功能已经完成。当前在线考试样板已经拥有三段连续非 CRUD 业务链路：

```text
Paper composition validation -> Exam publishing lifecycle -> Score statistics dashboard
```

### 17.1 已新增后端能力

新增文件：

```text
generated_projects/online_exam_system/backend/src/main/java/com/bishefactory/generated/backend/dto/ExamScoreStatResult.java
generated_projects/online_exam_system/backend/src/main/java/com/bishefactory/generated/backend/service/ScoreStatService.java
generated_projects/online_exam_system/backend/src/main/java/com/bishefactory/generated/backend/service/impl/ScoreStatServiceImpl.java
generated_projects/online_exam_system/backend/src/main/java/com/bishefactory/generated/backend/controller/StatController.java
```

新增接口：

```text
GET /api/stat/exam-score
GET /api/stat/exam-score?examId=1
```

接口行为：

- 统计考试数量。
- 统计应考人数。
- 统计交卷人数。
- 计算平均分。
- 计算最高分。
- 计算及格率。
- 输出考试维度统计。
- 输出班级维度统计。
- 支持按 `examId` 过滤。
- 空筛选结果返回 0 值和空列表，不报错。

### 17.2 已新增前端页面

新增文件：

```text
generated_projects/online_exam_system/frontend/src/api/modules/stat.ts
generated_projects/online_exam_system/frontend/src/views/ScoreStatView.vue
```

已修改：

```text
generated_projects/online_exam_system/frontend/src/router/index.ts
generated_projects/online_exam_system/frontend/src/App.vue
generated_projects/online_exam_system/frontend/src/styles/base.css
```

新增页面入口：

```text
/score-stat
```

页面能力：

- 展示考试数量、应考人数、交卷人数、平均分、最高分、及格率。
- 支持按考试筛选。
- 展示考试维度统计表。
- 展示班级维度统计表。

### 17.3 验证结果

已执行：

```powershell
cd generated_projects\online_exam_system\backend
mvn.cmd clean compile -q

cd generated_projects\online_exam_system\frontend
npm run build
```

结果：

```text
backend compile=success
frontend build=success
```

烟测证据：

```text
generated_projects/online_exam_system/docs/score-stat-smoke.json
generated_projects/online_exam_system/build_log.json
```

烟测覆盖：

- `overall_stats_returned=true`
- `assigned_students_counted=true`
- `submitted_students_counted=true`
- `average_score_calculated=true`
- `highest_score_calculated=true`
- `pass_rate_calculated=true`
- `exam_filter_works=true`
- `class_dimension_returned=true`
- `empty_filter_returns_zero=true`

最新审计已纳入 `Business Feature Samples`：

```powershell
python audit_project.py
```

结果：

```text
Result: all checks passed
```

### 17.4 下一步建议

现在不建议继续只给 `online_exam_system` 手写更多功能。当前更重要的下一步是把这三段差异化功能的经验抽象成流水线能力。

建议进入下一阶段：

```text
business_feature_scaffold.py
```

目标不是立刻自动生成所有复杂业务，而是先抽象出稳定模式：

- 读取 `business_blueprints.json`。
- 为指定项目生成业务功能目录或计划。
- 生成后端 DTO / Service / Controller 的骨架。
- 生成前端 API / View / Route 的骨架。
- 生成 smoke 测试脚本或 smoke JSON 模板。
- 生成 audit 检查项模板。

建议先不要碰 10 个项目全量自动业务生成。先把 `online_exam_system` 的三段功能整理为可复用模板和生成规则，再选一个新项目迁移第一个差异化功能做试点。

## 18. 2026-06-09 Business Feature Scaffold v1 Completed

Current stage has added the first version of the business feature planning scaffold:

```text
bishe_factory/business_feature_scaffold.py
run_business_feature_scaffold.py
```

This generator does not create complex backend or frontend business code yet. It reads `business_blueprints.json` and turns project-level business differentiation into auditable planning artifacts.

Generated structure:

```text
generated_projects/{slug}/business_features/{feature_slug}/
├── feature-plan.json
├── backend-plan.md
├── frontend-plan.md
├── smoke-plan.json
└── audit-plan.md
```

`feature-plan.json` records `project_slug`, `slug`, `feature_index`, `differentiation_goal`, `feature`, `frontend_page`, `api_focus`, `acceptance_check`, `business_flows`, and `thesis_angles`. The generator also updates the project `manifest.json` with `business_feature_scaffold.stage=planned` and the planned feature list.

Usage:

```powershell
python run_business_feature_scaffold.py online_exam_system --feature-index 0
python run_business_feature_scaffold.py online_exam_system --all
```

Recommended next step: either upgrade these planning artifacts into real code generation templates for DTO, Service, Controller, frontend API, View, Route, and smoke evidence, or run a second project first to verify that the blueprint-to-plan path migrates cleanly.

`audit_project.py` now checks the new source files, the `online_exam_system` business feature plan directories, required plan files, required `feature-plan.json` fields, and the `manifest.json` `business_feature_scaffold` entry.
