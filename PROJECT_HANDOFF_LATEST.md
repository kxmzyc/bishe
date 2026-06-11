# PROJECT_HANDOFF_LATEST

## 2026-06-11 API Config Editing Closed

当前优先级仍为 `order-taking console automation first`。本轮完成“对接入 API 进行修改和保存”的控制台能力，没有推进剩余项目深业务化。

硬约束保持：

- 未修改 `engine.py`、`sql_parser.py`、`backend_scaffold.py`、`frontend_scaffold.py`。
- 保留既有同步 API、异步 job API、订单交付验收 API。

完成内容：

1. 配置保存后端：
   - `bishe_factory/config.py` 新增 `save_config_values(values)`。
   - 只允许写入白名单字段：`BASE_URL`、`MODEL`、`API_KEY`、`CONCURRENCY`、`REQUEST_TIMEOUT`、`MAX_RETRIES`、`PORT`。
   - 校验接口地址、模型名、并发、超时、重试、端口范围。
   - `API_KEY` 前端留空时保留原密钥，不回显完整密钥，只返回脱敏提示。

2. 新增 API：
   - `POST /api/config`
   - 保存到 `.env`，并在当前没有生成任务运行时即时刷新 `FactoryEngine` 和 `AssetEngine` 配置。
   - 如果项目生成或组件生成正在运行，会返回 409，提示停止或等待完成后再保存。

3. 前端控制台：
   - 左侧新增“API 接入配置”表单。
   - 可编辑接口地址、模型名称、API 密钥、并发、超时秒、重试、端口。
   - 保存成功/失败均有中文反馈。
   - 密钥输入框为空表示不修改原密钥。

验收证据：

- 新版服务启动在 `http://127.0.0.1:8767/`。
- `GET /api/config`: HTTP 200，返回脱敏配置，`has_api_key=true`。
- `POST /api/config`: HTTP 200，返回 `status=saved`，密钥保持已配置，端口保存为 `8765`。

验证结果：

- `python -m py_compile app.py bishe_factory\config.py`: success
- `node --check web\app.js`: success
- `python audit_project.py`: success, `Result: all checks passed`

## 2026-06-11 Order Delivery Check UI Closed

当前优先级仍为 `order-taking console automation first`。本轮在交付包文档自动化之后，继续完成订单交付验收可视化，并按用户要求优化前端中文文案，减少可见英文比例。没有推进剩余项目深业务化。

硬约束保持：

- 未修改 `engine.py`、`sql_parser.py`、`backend_scaffold.py`、`frontend_scaffold.py`。
- 保留既有同步 API 和异步 job API。

完成内容：

1. 新增 `bishe_factory/delivery_check.py`。
   - 暴露 `get_order_delivery_check(order_id)`。
   - 优先检查 `order_center/workspaces/{order_id}/{package_name}`，workspace 不存在时兜底检查 zip。
   - 返回 `runnable`、`docs_complete`、`source_complete`、`missing_docs`、`missing_runtime`、`build_status`、`failure_reason`、`download_url` 等交付验收信息。

2. 新增 API：
   - `GET /api/orders/{order_id}/delivery-check`
   - 正常包会返回 `status=passed`、`status_label=可交付`。
   - 失败/不完整包会返回 `status=blocked`、`status_label=需处理`，并带失败原因。

3. 前端 `web/` 已优化：
   - 订单历史改为“订单历史与交付检查”。
   - 每条订单展示：可交付/需处理、可运行、文档数量、后端构建、前端构建、失败原因、缺失项。
   - 增加“重新检查”按钮。
   - 控制台可见文案尽量中文化：按钮、状态、刷新、任务、流水线步骤、定制选项等已改为中文；保留必要专业词和文件名。

4. 新增自动验收脚本：
   - `run_delivery_check_acceptance.py`
   - 生成 `online_exam_system` Quick Export 正常样例并断言 15/15 文档齐全、可运行。
   - 生成受控失败包并断言不可运行、仍包含 15/15 交付文档、失败包启动脚本不会执行 Maven。
   - 验收摘要写入 `order_center/delivery_check_acceptance_summary.json`。

验收证据：

- 正常验收样例：
  - export: `20260611_163825_online_exam_system_aa73e5ae`
  - order: `20260611_163826_quick_export_9e2f3b60`
  - delivery check: `runnable=true`, `docs_complete=true`, `present_docs_count=15`, `expected_docs_count=15`, backend/frontend build 均为 `success`
- 失败包验收样例：
  - order: `20260611_163826_delivery_check_failed_acceptance_f4316060`
  - delivery check: `runnable=false`, `docs_complete=true`, `status=blocked`
  - `scripts/start-backend.bat` 不包含 `mvn spring-boot:run`，并包含“不是可运行源码包”说明。
- 新版本地控制台已启动：
  - URL: `http://127.0.0.1:8766/`
  - `GET /api/orders/20260611_163826_quick_export_9e2f3b60/delivery-check`: HTTP 200，返回 `status_label=可交付`。

验证结果：

- `python -m py_compile app.py bishe_factory\delivery_check.py run_delivery_check_acceptance.py bishe_factory\delivery_docs.py bishe_factory\order_manager.py bishe_factory\project_exporter.py`: success
- `node --check web\app.js`: success
- `python run_delivery_check_acceptance.py`: success
- `python audit_project.py`: success, `Result: all checks passed`

后续建议仍沿接单控制台自动化主线推进。下一步可考虑：订单详情抽屉/页面、客户交付备注模板、订单筛选搜索、下载前最终确认，不建议切回剩余项目深业务化，除非用户明确改变优先级。

## 2026-06-11 Delivery Docs Automation Closed

当前优先级仍为 `order-taking console automation first`。本轮只完成交付包文档自动化，没有继续推进剩余项目深业务化。

硬约束保持：

- 未修改 `engine.py`、`sql_parser.py`、`backend_scaffold.py`、`frontend_scaffold.py`。
- 保留既有同步 API 和异步 job API。
- 新增/更新的交付输出仍写入 `delivery_exports/`、`order_center/` 等既有交付目录。

完成内容：

1. 新增 `bishe_factory/delivery_docs.py`。
   - 暴露 `write_delivery_docs(package_root, order=None, delivery=None)`。
   - 自动检测 `manifest.json`、`build_log.json`、`backend/src/main/resources/application.yml`、`backend/src/main/resources/db/init-db.sql`、`seed-data.sql` / `demo-seed.sql`、`frontend/package.json`。
   - 正常源码包写入面向 Windows 零基础客户的中文启动文档。
   - 失败/不完整包会明确写明“不是可运行源码包”，并让启动脚本停止，不会误导客户继续运行。

2. 自动生成的交付文件：
   - `00-先看我-启动说明.md`
   - `README.md`
   - `docs/01-电脑环境准备-Windows.md`
   - `docs/02-导入数据库.md`
   - `docs/03-启动后端.md`
   - `docs/04-启动前端.md`
   - `docs/05-演示账号和功能入口.md`
   - `docs/06-常见问题排查.md`
   - `docs/07-项目结构说明.md`
   - `docs/08-交付验收清单.md`
   - `docs/BUILD_AND_AUDIT_REPORT.md`
   - `docs/ORDER_INFO_READABLE.md`
   - `scripts/check-env.bat`
   - `scripts/start-backend.bat`
   - `scripts/start-frontend.bat`

3. 已接入打包入口：
   - `bishe_factory/order_manager.py`: `create_delivery_order()` 在 zip 前调用 `write_delivery_docs(package_root, order=order)`。
   - `bishe_factory/project_exporter.py`: legacy Quick Export zip 在 zip 前调用 `write_delivery_docs(package_root, delivery=delivery)`。

验收证据：

- 生成 `online_exam_system` Quick Export 样例：
  - legacy export: `20260611_141124_online_exam_system_98fa5ee2`
  - legacy zip: `delivery_exports/packages/20260611_141124_online_exam_system_98fa5ee2.zip`
  - order: `20260611_141125_quick_export_9d005912`
  - order zip: `order_center/packages/20260611_141125_quick_export_9d005912.zip`
- 已检查 legacy zip 和 order zip：上述 15 个目标文档/脚本均存在。
- 已检查 `00-先看我-启动说明.md`：包含 Windows、JDK 17、Maven、Node.js、MySQL、backend、frontend、`backend/src/main/resources/db/init-db.sql`、`seed-data.sql`。
- 失败包行为验收：
  - failed order: `20260611_141221_delivery_docs_failed_smoke_3e7fbd0e`
  - failed zip: `order_center/packages/20260611_141221_delivery_docs_failed_smoke_3e7fbd0e.zip`
  - `00-先看我-启动说明.md` 包含“不是可运行源码包”。
  - `scripts/start-backend.bat` 包含失败说明，且不会执行 `mvn spring-boot:run`。

验证结果：

- `python -m py_compile bishe_factory\delivery_docs.py bishe_factory\order_manager.py bishe_factory\project_exporter.py`: success
- `node --check web\app.js`: success
- `python audit_project.py`: success, `Result: all checks passed`

当前交付包文档自动化里程碑已关闭。后续如果继续接单控制台自动化，建议只围绕订单可视化、下载验收和客户交付体验继续小步迭代，不要切回剩余项目深业务化，除非用户明确改变优先级。

## 2026-06-11 Pause Handoff: Delivery Docs Automation Not Started

The user is opening a new window. The next window should read this section first and continue the unfinished delivery-package documentation automation milestone.

Current priority:

- Keep working on `order-taking console automation first`.
- Do not continue remaining-project deep-business expansion.
- The next milestone is **delivery package documentation automation**, focused on making every generated zip understandable and runnable for customers with almost no programming background.

Hard constraints still apply:

- Do not modify:
  - `engine.py`
  - `sql_parser.py`
  - `backend_scaffold.py`
  - `frontend_scaffold.py`
- Keep generated delivery/order outputs outside `generated_projects/` where possible.
- Preserve existing synchronous APIs and async job APIs.
- The working tree is dirty from earlier phases; do not revert unrelated changes.
- After the milestone is implemented, run:
  - `python -m py_compile` on touched Python files
  - `node --check web/app.js`
  - `python audit_project.py`
  - then record results in this handoff file.

User-confirmed documentation scope:

1. Only support Windows customers. No macOS/Linux instructions are needed now.
2. Add Windows helper `.bat` scripts.
3. Documentation language should be Chinese, except unavoidable professional terms such as Java, Maven, Node.js, MySQL, npm, backend, frontend, API.
4. Do **not** add thesis/defense documentation in this milestone. First make the project package easy to deliver, configure, and run.

Implementation has **not started yet**:

- `bishe_factory/delivery_docs.py` does not exist yet.
- No code changes for delivery-doc automation have been applied in this paused window.
- The next window should start from implementation, not from investigation from scratch.

Recommended implementation plan:

1. Add `bishe_factory/delivery_docs.py`.
   - Public function suggestion: `write_delivery_docs(package_root: Path, order: dict[str, Any] | None = None, delivery: dict[str, Any] | None = None) -> dict[str, Any]`.
   - It should inspect the package root and detect:
     - `manifest.json`
     - `build_log.json`
     - `backend/src/main/resources/application.yml`
     - `backend/src/main/resources/db/init-db.sql`
     - `backend/src/main/resources/db/seed-data.sql` or `demo-seed.sql`
     - `frontend/package.json`
   - If backend/frontend are missing, generate a clear failed-package note instead of pretending it is runnable.

2. Generated normal-package files should include at least:
   - `00-先看我-启动说明.md`
   - `README.md`
   - `docs/01-电脑环境准备-Windows.md`
   - `docs/02-导入数据库.md`
   - `docs/03-启动后端.md`
   - `docs/04-启动前端.md`
   - `docs/05-演示账号和功能入口.md`
   - `docs/06-常见问题排查.md`
   - `docs/07-项目结构说明.md`
   - `docs/08-交付验收清单.md`
   - `docs/BUILD_AND_AUDIT_REPORT.md`
   - `docs/ORDER_INFO_READABLE.md`
   - `scripts/check-env.bat`
   - `scripts/start-backend.bat`
   - `scripts/start-frontend.bat`

3. Document style requirements:
   - Treat customers as near-zero-code beginners.
   - Explain every step as: what this step is for, where to click/open, what command to copy, what successful output looks like, and what to do if it fails.
   - Prefer Windows PowerShell instructions.
   - Tell customers to unzip into a simple path, for example `D:\bishe-delivery\项目名`, to avoid Chinese-path and space-path problems.
   - Explain professional words on first use:
     - backend: 后端，负责数据和业务接口
     - frontend: 前端，负责浏览器页面
     - database/MySQL: 数据库存项目数据
     - dependency/npm/Maven: 项目运行前需要下载的依赖工具
   - Avoid telling customers to edit source code except `application.yml` database connection values.

4. Windows helper scripts:
   - `scripts/check-env.bat`
     - Print detected Java, Maven, Node.js, npm versions.
     - Pause at the end so beginners can screenshot errors.
   - `scripts/start-backend.bat`
     - `cd /d "%~dp0..\backend"`
     - run `mvn spring-boot:run`
     - pause on failure/end.
   - `scripts/start-frontend.bat`
     - `cd /d "%~dp0..\frontend"`
     - run `npm install` then `npm run dev`
     - pause on failure/end.
   - Scripts should not auto-install software.

5. Hook documentation generation into packaging:
   - In `bishe_factory/order_manager.py`, call `write_delivery_docs(package_root, order=order)` before zipping in `create_delivery_order()`.
   - In `bishe_factory/project_exporter.py`, also call it for the legacy Quick Export workspace before creating the legacy zip, passing `delivery=delivery`.
   - Do not change the generator files listed in hard constraints.

6. Acceptance checks:
   - Generate a Quick Export job or direct Quick Export for `online_exam_system`.
   - Unzip or inspect the resulting order zip and verify the files above exist.
   - Confirm `00-先看我-启动说明.md` mentions Windows, JDK 17, Maven, Node.js, MySQL, backend, frontend, and the database SQL paths.
   - Confirm helper scripts exist under `scripts/`.
   - Confirm failed-package behavior by either using an existing failed pipeline package or creating a controlled missing-backend package if simple.
   - Run the required checks and update this handoff.

Next-window prompt:

```text
继续执行 bishe 工厂项目。回答中文。请先阅读 PROJECT_HANDOFF_LATEST.md 顶部的 “2026-06-11 Pause Handoff: Delivery Docs Automation Not Started”。

当前优先级仍然是接单控制台自动化优先，不要继续推进剩余项目深业务化。不要修改 engine.py、sql_parser.py、backend_scaffold.py、frontend_scaffold.py。

异步 job 机制已经完成并通过 audit。现在继续未完成的里程碑：交付包文档自动化。

用户已确认：
1. 文档只面向 Windows 客户；
2. 可以加入 Windows .bat 辅助脚本；
3. 文档语言用中文，专业名词可以保留英文；
4. 暂时不要做论文/答辩说明，先保证项目交付包能让零基础客户按步骤配置并跑通。

请按交接文档中的实现计划执行：
- 新增 bishe_factory/delivery_docs.py；
- 自动生成 00-先看我-启动说明.md、README.md、docs 下的 Windows 环境准备/数据库导入/后端启动/前端启动/演示账号和功能入口/常见问题/项目结构/验收清单/构建审计报告/订单可读信息；
- 生成 scripts/check-env.bat、scripts/start-backend.bat、scripts/start-frontend.bat；
- 在 order_manager.py 的 create_delivery_order() 中接入文档生成；
- 在 project_exporter.py 的 legacy Quick Export zip 生成前也接入文档生成；
- 正常源码包要详细指导小白运行，失败包要明确说明这不是可运行源码包；
- 完成后生成 online_exam_system 的 Quick Export 样例包验收文档文件是否存在；
- 运行 python -m py_compile、node --check web/app.js、python audit_project.py；
- 把结果写回 PROJECT_HANDOFF_LATEST.md。
```

## 2026-06-11 Async Job Milestone Closed: Order Console Polling

Current priority remains `order-taking console automation first`. Do not continue remaining-project deep-business work unless the user explicitly changes priority.

Hard constraints preserved:

- Did not modify `engine.py`, `sql_parser.py`, `backend_scaffold.py`, or `frontend_scaffold.py`.
- Existing synchronous worker endpoints remain available for backward compatibility.
- New job state is stored under `order_center/jobs/`.

Scope completed:

1. Added `bishe_factory/job_manager.py`.
   - Creates lightweight job records with `queued`, `running`, `completed`, and `failed` states.
   - Runs existing synchronous workers in daemon threads.
   - Persists `result`, `error`, `order_id`, and `order_download_url`.
   - Uses a reentrant lock around job reads/writes to avoid Windows polling/write replacement conflicts.

2. Added additive job APIs in `app.py`.
   - `POST /api/jobs/quick-export`
   - `POST /api/jobs/basic-customize`
   - `POST /api/jobs/ui-style-customize`
   - `POST /api/jobs/new-project-pipeline`
   - `GET /api/jobs`
   - `GET /api/jobs/{job_id}`

3. Updated `web/` order console.
   - Quick Export, Basic Customize, UI Style Customize, and New Project Pipeline now submit jobs and poll status.
   - Current form result panels show job IDs and final order download links.
   - Added an Async Jobs list with status, error text, order ID, and download link.
   - Order History still uses the unified order center.

Acceptance evidence:

- Quick Export job completed with order download:
  - job: `20260611_123914_quick_export_21e633a5`
  - order: `20260611_123914_quick_export_94cde7c2`
- Template-copy New Project Pipeline job completed with order download:
  - job: `20260611_123915_new_project_pipeline_ef91806b`
  - order: `20260611_123941_new_project_pipeline_7dc0b9fe`
- Failed job persisted error information:
  - job: `20260611_123942_quick_export_f9d272d5`
  - error: `project not found: missing_project`
- One interrupted smoke-test job from before the Windows write-lock fix was marked failed instead of leaving a stale queued job:
  - job: `20260611_123253_quick_export_338aa2ab`

Verification completed:

- `python -m py_compile app.py bishe_factory\job_manager.py`: success
- `node --check web\app.js`: success
- `python audit_project.py`: success, `Result: all checks passed`

Next recommended milestone:

- Continue with delivery package documentation: README, startup instructions, DB import instructions, demo account notes, build/audit report, and thesis/design notes.

## 2026-06-11 Pause Handoff: Order Console Automation State

The user paused this window because the context is getting long. Do not start another implementation chunk in this window after this handoff update. The next window should read this top section first, then continue from the remaining plan below.

Current priority:

- The project priority is still `order-taking console automation first`.
- Do not resume broad deep-business expansion for the remaining projects unless the user explicitly changes priority.
- `CONSOLE_UPGRADE_SPEC.md` is still missing, so this handoff plus the user's inline plan remain the working spec.

Hard constraints:

- Do not modify:
  - `engine.py`
  - `sql_parser.py`
  - `backend_scaffold.py`
  - `frontend_scaffold.py`
- Keep new order/export/customization/pipeline outputs outside `generated_projects/` where possible.
- After each completed console milestone, run `python audit_project.py`.
- The working tree is already dirty from earlier phases and generated outputs. Do not revert unrelated changes.

Completed console automation work:

1. Step 1 Quick Export is closed.
   - Implemented `bishe_factory/project_exporter.py`.
   - Added project list, quick export create, and quick export zip download APIs.
   - Added the order/export tab and Quick Export form in `web/`.
   - Acceptance package was created from `online_exam_system` and includes delivery metadata.

2. Step 2 Basic Information Replacement is closed.
   - Implemented `customize_basic()` in `bishe_factory/project_customizer.py`.
   - Added the backend API and frontend form.
   - Output is written under `customized_projects/`.
   - Acceptance verified project title replacement and theme color replacement.

3. Step 3 UI Style Customization is closed.
   - Added 3 layout templates and 3 login-page templates in `bishe_factory/project_customizer.py`.
   - Added the backend API and frontend form.
   - Acceptance verified copied UI files, route insertion, theme replacement, and frontend build.

4. Step 4 New Project Pipeline is closed for the stable template-copy path.
   - Implemented `bishe_factory/new_project_pipeline.py`.
   - Added `POST /api/new-project-pipeline`.
   - Added the frontend 4-step pipeline form.
   - Template-copy acceptance used `online_exam_system`, produced 9 visible statuses, and backend compile succeeded.

5. Unified order center is implemented.
   - Added `bishe_factory/order_manager.py`.
   - Added APIs:
     - `GET /api/orders`
     - `GET /api/orders/{order_id}`
     - `GET /api/orders/{order_id}/download`
   - Order records are stored under `order_center/records/`.
   - Downloadable order packages are stored under `order_center/packages/`.
   - Packages include `ORDER_DELIVERY.md` and `order-info.json`.
   - Quick Export, Basic Customize, UI Style Customize, and New Project Pipeline now create order records/packages where applicable.

6. Real-generate pipeline mode was added without changing the forbidden generator files.
   - `pipeline_mode=template_copy` remains the stable default.
   - `pipeline_mode=real_generate` calls the existing `FactoryEngine`, `scaffold_backend()`, and `scaffold_frontend()`.
   - Temporary generated output is moved/copy-packaged into `pipeline_projects/`.
   - Temporary `generated_projects/<new_slug>` output is removed so the audit contract for the fixed 10 manifests is not disturbed.
   - Known blocker: the external API key group is disabled, so real generation currently fails with HTTP 403 `GROUP_DISABLED`.
   - The failure path is acceptable for now: it returns a failed summary and creates a failed order package instead of crashing the console.

Current API surface:

- Existing generation console APIs remain.
- Order automation APIs now include:
  - `GET /api/projects`
  - `POST /api/quick-export`
  - `GET /api/quick-export/{export_id}/download`
  - `POST /api/basic-customize`
  - `POST /api/ui-style-customize`
  - `POST /api/new-project-pipeline`
  - `GET /api/orders`
  - `GET /api/orders/{order_id}`
  - `GET /api/orders/{order_id}/download`

Current UI surface:

- `web/index.html`, `web/app.js`, and `web/styles.css` include the `Order / Export` console area.
- The console supports:
  - Quick Export
  - Basic information replacement
  - UI style customization
  - New project pipeline 4-step form
  - Order history list and download links

Last known verification before this pause:

- `python -m py_compile app.py bishe_factory/order_manager.py bishe_factory/project_exporter.py bishe_factory/project_customizer.py bishe_factory/new_project_pipeline.py`: passed.
- `node --check web/app.js`: passed.
- `python audit_project.py`: passed with `Result: all checks passed`.
- Template-copy pipeline acceptance passed and created an order package.
- Real-generate acceptance could not fully pass because the API key group is disabled, but failed-order packaging works.

Known caveats:

- Long-running console actions are still synchronous. This is the next engineering problem.
- Maven/JDK paths are still hardcoded in `bishe_factory/new_project_pipeline.py`:
  - Maven: `F:/apache-maven-3.9.16-bin/bin/mvn.cmd`
  - Java: `C:/Users/kxm/.jdks/graalvm-jdk-17.0.12`
- Some Chinese payloads display as mojibake in PowerShell output, but the project has been using English/ASCII handoff notes to avoid making the Markdown unreadable.
- Real generation cannot fully pass until the external API credentials/key group are fixed.

Recommended next engineering milestone:

1. Add asynchronous job handling for long-running console tasks.
   - Keep existing synchronous helper functions as internal workers.
   - Add a lightweight job manager under `bishe_factory/`, for example `job_manager.py`.
   - Job records should capture `job_id`, `kind`, `status`, `created_at`, `updated_at`, progress messages, result, and error.
   - Store job state under a new non-generated output directory such as `order_center/jobs/`.
   - Avoid adding a database dependency for this milestone.

2. Add polling APIs.
   - Prefer additive APIs so existing endpoints do not have to be broken immediately.
   - Suggested shape:
     - `POST /api/jobs/quick-export`
     - `POST /api/jobs/basic-customize`
     - `POST /api/jobs/ui-style-customize`
     - `POST /api/jobs/new-project-pipeline`
     - `GET /api/jobs`
     - `GET /api/jobs/{job_id}`
   - Each job should create/update the order record after completion or failure.

3. Update the `web/` order console.
   - Submit long-running actions as jobs.
   - Poll job status.
   - Show queued/running/completed/failed states.
   - Show the order download link after the job produces an order.

4. Verification for the async milestone.
   - Run `python -m py_compile` on touched Python files.
   - Run `node --check web/app.js`.
   - Run a small API-level acceptance for at least Quick Export and template-copy New Project Pipeline.
   - Run `python audit_project.py`.

5. After async jobs, improve delivery package documentation.
   - Add richer README/startup notes to generated order packages.
   - Include DB import instructions, demo account notes, build/audit summary, and thesis/design talking points.

6. When the external API key is fixed, rerun real-generate acceptance.
   - Example topic: `Vue3 Spring Boot club activity real generation acceptance system`.
   - Expected: real generation completes, backend scaffold compiles, frontend scaffold/build path succeeds or reports a concrete local fix, and an order package is produced.

Detailed prompt for the next window:

```text
Continue the bishe factory project. Reply in Chinese to the user. Before doing any work, read PROJECT_HANDOFF_LATEST.md, especially the top section "2026-06-11 Pause Handoff: Order Console Automation State" and the older "2026-06-10 Strategy Pivot Handoff: Console Automation First" section.

Current priority: order-taking console automation first. Do not continue deep-business expansion for the remaining projects unless the user explicitly changes priority.

Hard constraints:
1. Do not modify engine.py, sql_parser.py, backend_scaffold.py, or frontend_scaffold.py.
2. Keep new order/export/customization/pipeline outputs outside generated_projects/ where possible.
3. CONSOLE_UPGRADE_SPEC.md is missing; use PROJECT_HANDOFF_LATEST.md and the user's inline plan as the spec.
4. After each completed console milestone, run python audit_project.py.
5. The working tree is dirty from earlier work; do not revert unrelated files.

Already completed:
- Step 1 Quick Export is closed.
- Step 2 Basic Information Replacement is closed.
- Step 3 UI Style Customization is closed.
- Step 4 New Project Pipeline is closed for template_copy mode.
- Unified order center is implemented with records and zip packages under order_center/.
- APIs exist for projects, quick export, basic customize, UI style customize, new project pipeline, order list/detail/download.
- The web console has an Order / Export area with Quick Export, Basic Customize, UI Style Customize, New Project Pipeline, and Order History.
- Last known checks passed: py_compile, node --check web/app.js, and python audit_project.py.
- real_generate mode exists, but external API currently fails with HTTP 403 GROUP_DISABLED. The failure path creates a failed order package correctly.

Start by doing a quick state check:
1. Inspect PROJECT_HANDOFF_LATEST.md.
2. Inspect app.py routes and the order modules if needed.
3. Run git status only for awareness; do not revert unrelated changes.

Next implementation milestone:
Build asynchronous job handling for long-running order console actions.
- Add a lightweight job manager, preferably bishe_factory/job_manager.py.
- Store job records under order_center/jobs/.
- Keep existing synchronous exporter/customizer/pipeline functions as worker functions.
- Add additive polling APIs, for example POST /api/jobs/quick-export, POST /api/jobs/basic-customize, POST /api/jobs/ui-style-customize, POST /api/jobs/new-project-pipeline, GET /api/jobs, and GET /api/jobs/{job_id}.
- Update web/app.js and related HTML/CSS so the order console submits jobs, polls status, and shows the final order download link.
- Preserve the existing direct endpoints if possible for backward compatibility.

Acceptance for the async milestone:
1. Quick Export can be submitted as a job and finishes with an order download link.
2. Template-copy New Project Pipeline can be submitted as a job and finishes with an order download link.
3. Failed jobs persist error information and do not crash the console.
4. Run python -m py_compile on touched Python files.
5. Run node --check web/app.js.
6. Run python audit_project.py and record the result in PROJECT_HANDOFF_LATEST.md.

After async jobs are closed, continue with delivery package documentation: README, startup instructions, DB import instructions, demo account notes, build/audit report, and thesis/design notes.
```

## 2026-06-10 Step 4 Completion: New Project Pipeline Closed

Step 4 of the console automation pivot is closed.

Scope completed:

1. Implemented `bishe_factory/new_project_pipeline.py`.
   - Accepts a new topic.
   - Generates a safe output slug.
   - Uses a verified template project, default `online_exam_system`.
   - Copies the template into `pipeline_projects/` without `node_modules`, `target`, `dist`, caches, or IDE files.
   - Replaces copied project metadata and visible project titles.
   - Updates copied backend `pom.xml` artifactId.
   - Updates copied frontend `package.json` name.
   - Runs backend `mvn clean compile -q`.
   - Writes `pipeline-info.json` and `build_log.json`.

2. Added the backend API:
   - `POST /api/new-project-pipeline`

3. Added the frontend 4-step form in the order/export tab.
   - Step 1: topic input.
   - Step 2: template project selection.
   - Step 3: visible pipeline scope.
   - Step 4: run button.
   - Result area shows the 9 visible pipeline statuses:
     - `topic_received`
     - `slug_created`
     - `template_selected`
     - `project_copied`
     - `metadata_replaced`
     - `backend_prepared`
     - `frontend_prepared`
     - `backend_compile`
     - `delivery_summary`

Acceptance evidence:

- Input topic: `基于Vue3和Spring Boot的社团活动管理系统`
- Template project: `online_exam_system`
- Successful output directory: `pipeline_projects/vue3-spring-boot-9dd399e4`
- `pipeline-info.json` status: `completed`
- Visible status count: `9`
- All 9 statuses are `completed`
- Backend compile: `success`, return code `0`
- Verified backend compile output exists:
  - `pipeline_projects/vue3-spring-boot-9dd399e4/backend/target/classes`

Failure/fix loop:

- First pipeline run in the sandbox produced 9 statuses but failed at `backend_compile`.
- Root cause: Maven needed to resolve Spring Boot dependencies, but sandboxed network access returned permission denied.
- Fix: reran the same pipeline acceptance command with approved escalation so Maven could access the network/user Maven cache.
- Result after escalation: backend compile succeeded and the pipeline completed.

Verification:

- `python -m py_compile app.py bishe_factory/project_exporter.py bishe_factory/project_customizer.py bishe_factory/new_project_pipeline.py`: success
- `node --check web/app.js`: success
- `python audit_project.py`: success, `Result: all checks passed`

Constraints preserved:

- Did not continue deep-business work for the remaining projects.
- Did not intentionally modify `engine.py`, `sql_parser.py`, `backend_scaffold.py`, or `frontend_scaffold.py`.
- Pipeline outputs live outside `generated_projects/` so the existing 10-project audit contract is not disturbed.

Console automation pivot status:

- Step 1 Quick Export: closed.
- Step 2 Basic information replacement: closed.
- Step 3 UI style customization: closed.
- Step 4 New project pipeline: closed.

## 2026-06-10 Step 3 Completion: UI Style Customization Closed

Step 3 of the console automation pivot is closed.

Scope completed:

1. Added UI style customization to `bishe_factory/project_customizer.py`.
   - 3 layout templates:
     - `sidebar_dense`
     - `top_nav`
     - `split_workbench`
   - 3 login-page templates:
     - `clean_card`
     - `split_brand`
     - `admin_terminal`
   - `customize_ui_style()` copies the source project into `customized_projects/`, keeps the source unchanged, updates titles/theme, replaces `frontend/src/App.vue`, creates `frontend/src/views/LoginView.vue`, appends UI CSS, and inserts a `/login` route.
   - The copied `manifest.json` gets a `ui_style` metadata block.

2. Added the backend API:
   - `POST /api/ui-style-customize`

3. Added the frontend UI style customization form in the order/export tab.
   - Source project select.
   - Optional project name.
   - Theme color picker.
   - Layout template select.
   - Login template select.
   - Status/result panel.

Acceptance evidence:

- Source project: `online_exam_system`
- Project name: `智慧在线考试平台 UI 版`
- Theme color: `#2563eb`
- Layout template: `top_nav`
- Login template: `split_brand`
- Generated directory: `customized_projects/online_exam_system_ui_20260610_213159_3a003f76`
- Verified copied files:
  - `frontend/src/App.vue`: contains `layout-topnav`
  - `frontend/src/views/LoginView.vue`: contains `split-brand-login`
  - `frontend/src/router/index.ts`: contains `/login` and `LoginView`
  - `frontend/src/styles/base.css`: contains `#2563eb`

Build verification:

- Initial build attempt failed because the validation command used a relative path to the source `node_modules` from inside the customized frontend directory.
- Second build attempt found the CLI binaries but TypeScript still could not resolve frontend dependencies from the customized project.
- Fix: created a local Windows junction at the customized frontend `node_modules` pointing to `generated_projects/online_exam_system/frontend/node_modules`, avoiding a 129MB dependency copy while still verifying the customized source.
- Final command: `npm run build`
- Result: success. Vite emitted only dependency annotation and chunk-size warnings.

Verification:

- `python -m py_compile app.py bishe_factory/project_exporter.py bishe_factory/project_customizer.py`: success
- `node --check web/app.js`: success
- `python audit_project.py`: success, `Result: all checks passed`

Constraints preserved:

- Did not continue deep-business work for the remaining projects.
- Did not intentionally modify `engine.py`, `sql_parser.py`, `backend_scaffold.py`, or `frontend_scaffold.py`.
- UI style outputs live outside `generated_projects/` so the existing 10-project audit contract is not disturbed.

Next execution step:

1. Start Step 4 New project pipeline.
2. Implement `bishe_factory/new_project_pipeline.py`.
3. Add a frontend 4-step form.
4. Acceptance: input a new topic, show 9 visible pipeline statuses, and verify backend compile passes.
5. Then run `python audit_project.py`.

## 2026-06-10 Step 2 Completion: Basic Information Replacement Closed

Step 2 of the console automation pivot is closed.

Scope completed:

1. Implemented `bishe_factory/project_customizer.py` with `customize_basic()`.
   - Copies a source generated project into `customized_projects/`.
   - Keeps the source project unchanged.
   - Excludes rebuildable/heavy directories such as `node_modules`, `target`, and `dist`.
   - Replaces source project titles with the requested project name across copied text files.
   - Updates the copied `manifest.json` with `system_name`, `topic`, `customized_slug`, path metadata, and a `customization` block.
   - Updates the copied frontend `src/styles/base.css` with the requested theme color and derived palette.
   - Writes `CUSTOMIZATION_INFO.md` and `customization-info.json`.

2. Added the backend API:
   - `POST /api/basic-customize`

3. Added the frontend form in the order/export tab.
   - Source project select.
   - New project name input.
   - Theme color picker.
   - Status/result panel showing output directory, project name, color, and replacement count.

Acceptance evidence:

- Source project: `online_exam_system`
- New project name: `智慧在线考试平台`
- Theme color: `#0f766e`
- Generated directory: `customized_projects/online_exam_system_basic_20260610_212538_f22e8bad`
- Verified copied files:
  - `manifest.json`: `system_name=智慧在线考试平台`, `customization.theme_color=#0f766e`
  - `frontend/src/App.vue`: contains `智慧在线考试平台`
  - `frontend/index.html`: contains `智慧在线考试平台`
  - `frontend/src/views/DashboardView.vue`: contains `智慧在线考试平台`
  - `frontend/src/styles/base.css`: contains `#0f766e`

Verification:

- `python -m py_compile app.py bishe_factory/project_exporter.py bishe_factory/project_customizer.py`: success
- `node --check web/app.js`: success
- `python audit_project.py`: success, `Result: all checks passed`

Constraints preserved:

- Did not continue deep-business work for the remaining projects.
- Did not intentionally modify `engine.py`, `sql_parser.py`, `backend_scaffold.py`, or `frontend_scaffold.py`.
- Customized projects live outside `generated_projects/` so the existing 10-project audit contract is not disturbed.

Next execution step:

1. Start Step 3 UI style customization.
2. Prepare 3 layout templates and 3 login-page templates.
3. Implement switching logic.
4. Verify frontend build passes.
5. Then run `python audit_project.py`.

## 2026-06-10 Step 1 Completion: Quick Export Closed

Step 1 of the console automation pivot is closed.

Scope completed:

1. Implemented `bishe_factory/project_exporter.py`.
   - Lists generated projects from `generated_projects/*/manifest.json`.
   - Creates Quick Export zip packages under `delivery_exports/packages/`.
   - Copies project source while excluding rebuildable/heavy directories such as `node_modules`, `target`, `dist`, caches, and IDE files.
   - Writes `DELIVERY_INFO.md` and `delivery-info.json` into the packaged project.
   - Adds a `delivery` block to the packaged copy of `manifest.json`; source project files are not mutated.

2. Added the required `app.py` APIs.
   - `GET /api/projects`
   - `POST /api/quick-export`
   - `GET /api/quick-export/{export_id}/download`

3. Added the web console order/export tab.
   - Top-level tabs: generation console and order/export.
   - Quick Export form with project, customer name, project name, contact, and notes.
   - Status panel with packing/completed/failed states and zip download link.
   - Existing broken console strings/tags in the touched web files were repaired while keeping the same static HTML/CSS/JS architecture.

Acceptance evidence:

- Source project: `online_exam_system`
- Test customer: `张同学`
- Test project name: `在线考试管理系统交付版`
- Generated zip: `delivery_exports/packages/20260610_212044_online_exam_system_3991a7ec.zip`
- Zip contains:
  - `online_exam_system_delivery/DELIVERY_INFO.md`
  - `online_exam_system_delivery/delivery-info.json`
  - `online_exam_system_delivery/manifest.json`
- Packaged `manifest.json` contains the expected `delivery.customer_name`, `delivery.project_name`, `delivery.contact`, and `delivery.export_id` fields.

Verification:

- `python -m py_compile app.py bishe_factory/project_exporter.py`: success
- `node --check web/app.js`: success
- `python audit_project.py`: success, `Result: all checks passed`

Constraints preserved:

- Did not continue deep-business work for the remaining projects.
- Did not intentionally modify `engine.py`, `sql_parser.py`, `backend_scaffold.py`, or `frontend_scaffold.py`.
- Current working tree already contains many pre-existing generated-project changes from earlier phases; do not revert them unless explicitly requested.

Next execution step:

1. Start Step 2 Basic information replacement.
2. Implement `bishe_factory/project_customizer.py` with `customize_basic()`.
3. Add backend API and frontend form for basic information replacement.
4. Acceptance: choose `online_exam_system`, change project name and theme color, verify the new directory and file contents are correctly replaced.
5. Then run `python audit_project.py`.

## 2026-06-10 Strategy Pivot Handoff: Console Automation First

The user has changed priority. Do not continue broad deep-business work now. The business target is fast order fulfillment through a usable order-taking console, not completing every generated project as a perfect showcase.

Current source of truth:

- `CONSOLE_UPGRADE_SPEC.md` was requested by the user, but it is currently missing from the repository.
- Use the user's inline plan as the working spec until that file exists.
- Hospital Phase 1 is already closed in the section below, with smoke evidence and audit completed.
- No console automation code has been implemented yet in this pivot.

Hard constraints:

- Do not modify:
  - `engine.py`
  - `sql_parser.py`
  - `backend_scaffold.py`
  - `frontend_scaffold.py`
- Do not continue deep-business work for the remaining 8 projects until the console automation path is complete.
- After each console step, run `python audit_project.py` and record any failure/fix loop.
- Keep changes scoped to the console/export/customization/pipeline modules and web UI.

Execution order for the next window:

1. Quick Export
   - Implement `bishe_factory/project_exporter.py`.
   - Add three new `app.py` APIs for listing/exporting/downloading customer packages.
   - Add a `web/` order console tab with a Quick Export form and progress/download UI.
   - Acceptance: choose `online_exam_system`, fill customer/project info, and download a zip whose copied project content includes the replacements/evidence.
   - Then run `python audit_project.py`.

2. Basic information replacement
   - Implement `bishe_factory/project_customizer.py` with `customize_basic()`.
   - Add corresponding backend API and frontend form.
   - Acceptance: choose `online_exam_system`, change project name and theme color, verify the new directory and file contents are correctly replaced.
   - Then run `python audit_project.py`.

3. UI style customization
   - Prepare 3 layout templates and 3 login-page templates.
   - Implement switching logic.
   - Verify frontend build passes.
   - Then run `python audit_project.py`.

4. New project pipeline
   - Implement `bishe_factory/new_project_pipeline.py`.
   - Add a frontend 4-step form.
   - Acceptance: input a new topic, show 9 visible pipeline statuses, and verify backend compile passes.
   - Then run `python audit_project.py`.

Recommended next-window prompt:

ASCII-safe prompt for the next window:

```text
Continue the bishe factory project. The priority has changed from deep-business expansion to order-taking console automation first.

Read the latest section in PROJECT_HANDOFF_LATEST.md: "2026-06-10 Strategy Pivot Handoff: Console Automation First".

Important constraints:
1. Do not continue deep-business work for the remaining 8 projects.
2. Do not modify engine.py, sql_parser.py, backend_scaffold.py, or frontend_scaffold.py.
3. CONSOLE_UPGRADE_SPEC.md is currently missing, so use this handoff and the user's inline four-step plan as the spec.
4. After each completed step, run python audit_project.py.

Start with Step 1: Quick Export.
- Implement bishe_factory/project_exporter.py.
- Add 3 APIs in app.py: project list, quick export create, zip download.
- Add a web console tab for order/export with a Quick Export form, status/progress UI, and download link.
- Acceptance: select online_exam_system, enter customer/project metadata, and download a zip package whose copied content contains the replacement/delivery information.
- After acceptance, run python audit_project.py.

Only after Step 1 is closed, continue Step 2 Basic Information Replacement, Step 3 UI Style Customization, and Step 4 New Project Pipeline.
```

```text
继续执行 bishe 工厂项目。当前优先级已经从深业务化切换为“接单控制台自动化优先”。

请先阅读根目录 PROJECT_HANDOFF_LATEST.md 最新的 “2026-06-10 Strategy Pivot Handoff: Console Automation First” 段落，并按其中顺序执行。

重要约束：
1. 不要继续推进剩余 8 个项目的深业务化。
2. 不要修改 engine.py、sql_parser.py、backend_scaffold.py、frontend_scaffold.py。
3. CONSOLE_UPGRADE_SPEC.md 当前缺失，先以本提示和交接文档里的四步计划为准。
4. 每完成一步都运行 python audit_project.py。

第一步先做 Quick Export：
- 实现 bishe_factory/project_exporter.py。
- 在 app.py 增加 3 个接口：项目列表、Quick Export 创建、zip 下载。
- 在 web/ 控制台增加“接单/导出”Tab，提供 Quick Export 表单、进度状态和下载链接。
- 验收：选择 online_exam_system，填写客户/项目基础信息，能下载到内容已替换或带交付信息的 zip。
- 验收后运行 python audit_project.py。

第一步闭环后，再继续第二步基础信息替换、第三步 UI 风格定制、第四步全新项目流水线。
```

## 2026-06-10 Completion Handoff: Hospital Deep-Business Phase 1 Closed

Hospital Phase 1 is closed for `generated_projects/hospital_appointment_system`.

What changed in this continuation:

1. Added and ran a focused hospital deep smoke script:
   - `run_hospital_deep_smoke.py`
   - It imports hospital `init-db.sql` and `demo-seed.sql`, starts the hospital backend on port `18092`, and verifies:
     - appointment slot inventory query
     - full-slot booking rejection
     - booking occupies inventory
     - cancellation releases inventory
     - rebooking after cancellation
     - check-in enters ordered visit queue

2. Fixed a hospital-only cancellation release SQL issue:
   - `generated_projects/hospital_appointment_system/backend/src/main/java/com/bishefactory/generated/backend/service/HospitalAppointmentDomainService.java`
   - The cancel flow now guards `booked_count - 1` with `CASE WHEN booked_count > 0 THEN booked_count - 1 ELSE 0 END` to avoid MySQL `BIGINT UNSIGNED` underflow.

3. Wrote smoke evidence under:
   - `generated_projects/hospital_appointment_system/docs/appointment-inventory-smoke.json`
   - `generated_projects/hospital_appointment_system/docs/appointment-cancel-release-smoke.json`
   - `generated_projects/hospital_appointment_system/docs/visit-queue-smoke.json`
   - `generated_projects/hospital_appointment_system/docs/doctor-schedule-availability-smoke.json`
   - `generated_projects/hospital_appointment_system/docs/hospital-deep-smoke-report.json`

4. Updated audit/build handoff records:
   - `generated_projects/hospital_appointment_system/build_log.json`
   - `AUDIT.md`
   - `PROJECT_HANDOFF_LATEST.md`

Verification completed:

- `python run_hospital_deep_smoke.py`: success
- hospital backend compile: `F:\apache-maven-3.9.16-bin\bin\mvn.cmd clean compile -q`: success
- hospital frontend build: `npm run build`: success
- `python run_acceptance_smoke.py --all`: success, 10 passed / 0 failed
- `python audit_project.py`: success, `Result: all checks passed`

Important constraints preserved:

- Did not modify `engine.py`, `sql_parser.py`, `backend_scaffold.py`, or `frontend_scaffold.py`.
- Did not advance the remaining 8 projects during this hospital Phase 1 closure.
- Next work may proceed to Phase 2 order from the prior handoff, starting with `takeout_order_system`.

## 2026-06-10 Pause Handoff: Hospital Deep-Business Phase In Progress

User requested a pause because the context is getting long. Do not continue broad Phase 2 or console work until the next window resumes from this handoff.

Current active target:

- Phase 1: deepen `generated_projects/hospital_appointment_system` from v0 business handlers into real domain logic.
- Required flows:
  - appointment slot inventory query
  - booking occupies inventory
  - cancellation releases inventory
  - check-in enters ordered visit queue

What has already been changed in this paused window:

1. Added a real domain service:
   - `generated_projects/hospital_appointment_system/backend/src/main/java/com/bishefactory/generated/backend/service/HospitalAppointmentDomainService.java`
   - It uses `JdbcTemplate` intentionally because generated SQL `TIME` columns are mapped as `LocalDateTime` in entities. The service handles DB time fields directly and avoids changing the core generator.
   - Implemented methods:
     - `findAvailableSlots(...)`
     - `bookAppointment(...)`
     - `cancelAppointment(...)`
     - `checkIn(...)`

2. Replaced hospital v0 business handler implementations with domain-service delegation:
   - `AppointmentInventoryControlServiceImpl` now delegates to `bookAppointment(...)`.
   - `DoctorScheduleConflictValidationServiceImpl` now delegates to `findAvailableSlots(...)`.
   - `VisitQueueOrderedServiceImpl` now delegates to `checkIn(...)`.

3. Added cancellation release entry point:
   - `AppointmentService` now declares `cancelAppointment(Long id, Map<String, Object> payload)`.
   - `AppointmentServiceImpl` delegates cancellation to `HospitalAppointmentDomainService`.
   - `AppointmentController` now exposes `POST /api/appointment/{id}/cancel`.

4. Adjusted hospital demo seed:
   - `generated_projects/hospital_appointment_system/backend/src/main/resources/db/demo-seed.sql`
   - The seeded appointment `900001` now has `queue_no = 0`, so the check-in flow can prove it enters the queue.

5. Verified after the Java changes:
   - Command run in `generated_projects/hospital_appointment_system/backend`:
     - `F:\apache-maven-3.9.16-bin\bin\mvn.cmd clean compile -q`
   - Result: success, return code 0.

Important constraints still in force:

- Do not modify core factory logic:
  - `engine.py`
  - `sql_parser.py`
  - `backend_scaffold.py`
  - `frontend_scaffold.py`
- Single-step failures should be logged and the broader task should continue where reasonable.
- For manual edits, keep changes scoped and use existing Spring Boot 3 + MyBatis-Plus style.

What is NOT done yet:

1. No hospital deep-business smoke script has been created yet.
2. No hospital `docs/*.json` smoke evidence has been generated yet.
3. `build_log.json` has not yet been updated with the hospital deep-business verification result.
4. `AUDIT.md` has not yet been updated for the hospital deep-business milestone.
5. Hospital frontend build has not been rerun after the backend changes, though backend compile already passed.
6. Full `audit_project.py` has not been rerun after this hospital partial implementation.

Recommended next actions in the next window:

1. Create a focused hospital smoke script, for example `run_hospital_deep_smoke.py`.
   - Reuse helpers from `run_acceptance_smoke.py` where practical.
   - It should import `init-db.sql`, optional `seed-data.sql`, and `demo-seed.sql`.
   - It should start hospital backend on an isolated port.
   - It should call and record:
     - `GET /api/appointments/available?doctorId=900001&date=2026-06-11`
     - a full-slot booking rejection against slot `900001`
     - a successful booking against slot `900002`
     - `POST /api/appointment/{newAppointmentId}/cancel`
     - booking again after cancellation to prove inventory release
     - `POST /api/appointments/900001/check-in`
   - Write evidence JSON files under:
     - `generated_projects/hospital_appointment_system/docs/appointment-inventory-smoke.json`
     - `generated_projects/hospital_appointment_system/docs/appointment-cancel-release-smoke.json`
     - `generated_projects/hospital_appointment_system/docs/visit-queue-smoke.json`
     - optionally `doctor-schedule-availability-smoke.json`

2. If smoke exposes SQL/time/type issues, fix only the hospital project files touched above.

3. Run verification:
   - hospital backend compile
   - hospital frontend `npm run build`
   - hospital deep smoke script
   - `python run_acceptance_smoke.py --all`
   - `python audit_project.py`

4. Update:
   - `generated_projects/hospital_appointment_system/build_log.json`
   - `AUDIT.md`
   - `PROJECT_HANDOFF_LATEST.md`

5. Only after Phase 1 is fully closed, continue Phase 2 in this order:
   - `takeout_order_system`
   - `library_borrow_system`
   - `dormitory_management_system`
   - `student_score_system`
   - `campus_recruitment_system`
   - `used_book_trade_system`
   - `campus_forum_system`
   - `lost_found_platform`

Suggested next-window prompt:

```text
请继续执行 bishe 工厂项目。先阅读根目录 PROJECT_HANDOFF_LATEST.md 最新的 “2026-06-10 Pause Handoff: Hospital Deep-Business Phase In Progress” 段落，接着从 Phase 1 未完成项继续：

1. 不要改 engine.py、sql_parser.py、backend_scaffold.py、frontend_scaffold.py。
2. 当前 hospital_appointment_system 已经部分深业务化，后端编译已通过，但还没写 smoke 证据。
3. 请先创建并运行 hospital 专用 deep smoke 脚本，验证号源查询、满号拒绝、预约占号、取消释放、释放后再预约、签到入队。
4. 将 smoke 证据写入 generated_projects/hospital_appointment_system/docs/。
5. 更新 hospital build_log.json、AUDIT.md、PROJECT_HANDOFF_LATEST.md。
6. 运行 hospital 后端编译、hospital 前端构建、python run_acceptance_smoke.py --all、python audit_project.py。
7. 如果失败，记录日志后修复 hospital 项目相关代码并重试；不要推进剩余 8 个项目，直到 hospital Phase 1 完整闭环。
```

## 2026-06-10 Delivery Hardening Completed

This update supersedes the earlier idea of manually sampling all 10 projects one by one. The current handoff state is automation-first: all generated projects were hardened and verified, while manual browser checks remain reserved for representative demos.

Completed in this round:

1. Frontend request hardening was applied to all 10 generated projects.
   - Script: `python run_delivery_hardening.py`
   - Summary: `generated_projects/delivery_hardening_summary.json`
   - Result: `10 success, 0 failed`
   - Effect: Axios failures now surface through `ElMessage.error(...)` instead of looking like a dead save button.

2. Vite proxy targets were made runtime-configurable for all generated projects.
   - Each `frontend/vite.config.ts` now supports `process.env.VITE_API_TARGET || 'http://127.0.0.1:8080'`.
   - The scaffold template in `bishe_factory/frontend_scaffold.py` was updated so future projects inherit the same behavior.

3. Representative demo seed SQL was added.
   - Script: `python run_demo_seed_patch.py`
   - Summary: `generated_projects/demo_seed_patch_summary.json`
   - Result: `2 success, 0 failed`
   - Files:
     - `generated_projects/takeout_order_system/backend/src/main/resources/db/demo-seed.sql`
     - `generated_projects/hospital_appointment_system/backend/src/main/resources/db/demo-seed.sql`
   - `run_acceptance_smoke.py` now imports `demo-seed.sql` after `init-db.sql` and `seed-data.sql` when present.

4. All 10 frontends were rebuilt after hardening.
   - Script: `python run_frontend_build_all.py --timeout 240`
   - Summary: `generated_projects/delivery_frontend_build_summary.json`
   - Result: `10 success, 0 failed`

5. Full runtime smoke was rerun across all 10 projects.
   - Script: `python run_acceptance_smoke.py --all`
   - Summary: `generated_projects/acceptance_smoke_report.json`
   - Result: `10 success, 0 failed`

6. Final audit was rerun.
   - Script: `python audit_project.py`
   - Result: `Result: all checks passed`

Current boundary:

- `online_exam_system` remains the deep business implementation sample.
- The other 9 projects have runnable CRUD plus v0 business handlers that pass build/runtime smoke, but their domain rules are still generic skeleton logic.
- The next useful work is not to manually inspect all 10 projects. It is to pick the next high-value representative system, preferably `hospital_appointment_system`, and deepen one or more v0 business handlers into real domain behavior with matching demo data and smoke evidence.

## 2026-06-10 最新阶段更新：Phase 6 可视化验收进行中

当前项目已经从“批量生成与编译验证”推进到“交付级运行验收与人工抽检”阶段。

### 已完成状态

1. 10 个项目的基础生成链路已闭环：
   - 后端 Spring Boot + MyBatis-Plus scaffold 已生成。
   - 前端 Vue3 + Element Plus CRUD scaffold 已生成。
   - 业务蓝图 `business_blueprints.json` 覆盖 10 个项目，每个项目 3 个差异化业务功能。

2. Phase 5 业务代码生成已完成：
   - `online_exam_system` 的 3 个业务功能已经是深度实现：
     - `POST /api/exam-paper/compose`
     - `POST /api/exam/publish`
     - `GET /api/stat/exam-score`
   - 其余 9 个项目均已生成 v0 业务功能骨架：
     - DTO
     - Service / ServiceImpl
     - Controller
     - frontend API module
     - frontend feature view

3. 全量自动化运行验收已通过：
   - 脚本：`python run_acceptance_smoke.py --all`
   - 结果：`10 success, 0 failed`
   - 报告：`generated_projects/acceptance_smoke_report.json`
   - 验收覆盖数据库导入、后端启动、CRUD API、每个项目 3 个业务 API、前端业务页面文件存在。

4. 最终静态审计已通过：
   - 脚本：`python audit_project.py`
   - 结果：`Result: all checks passed`

5. 可视化人工抽检进展：
   - `online_exam_system` 已由人工确认 CRUD 页面可以正常使用。
   - `takeout_order_system` 已完成抽检启动：
     - 后端：`http://127.0.0.1:18081`
     - 前端：`http://127.0.0.1:5181`
   - `takeout_order_system` 已验证接口：
     - `GET /api/sys-user?current=1&size=1`
     - `POST /api/cart/items`
     - `GET /api/stat/takeout-dashboard`
     - `POST /api/orders/checkout`
   - `takeout_order_system` 已修复“保存失败无提示”的前端体验问题：
     - 修改文件：`generated_projects/takeout_order_system/frontend/src/api/request.ts`
     - 现在后端 400/500 会弹出 `ElMessage.error`，不会再表现为点击保存没反应。
   - `takeout_order_system` 已补充当前数据库演示数据：
     - `sys_user`
     - `shop`
     - `dish_category`
     - `dish`

### 当前所在步骤

当前处于 Phase 6：交付级可视化验收与收口。

这意味着核心代码生成、批量构建、全量 smoke 已经通过；现在重点不再是继续大规模生成，而是确认项目在浏览器中能顺畅演示、能保存、能展示错误提示，并补齐最终交付文档。

### 当前风险与边界

1. `online_exam_system` 是深度业务样板项目，业务逻辑已经接近可讲解、可演示状态。
2. 其余 9 个项目当前业务功能是 v0 通用业务骨架，接口可运行，但领域逻辑还不是深度实现。
3. 部分生成项目的字段类型来自 SQL 自动映射，存在体验边界：
   - 例如 `TIME` 字段被映射为 `LocalDateTime`，前端需要传完整 `YYYY-MM-DDTHH:mm:ss`。
4. 多数项目已有 CRUD 页面，但还需要人工抽检保存、外键下拉、错误提示、演示数据是否足够。

### 建议下一步

1. 继续完成 `takeout_order_system` 的人工页面抽检：
   - 系统用户
   - 店铺
   - 菜品分类
   - 菜品
   - 购物车规则、商家看板、订单状态机 3 个业务页面

2. 将“保存失败可见化”能力推广到其余 9 个项目：
   - 统一修改各项目 `frontend/src/api/request.ts`
   - 后端错误统一弹出提示
   - 避免用户误判为按钮失效

3. 为每个项目补充最小演示数据：
   - 至少保证核心外键链路有可选项
   - 每个项目优先补 3-5 张核心表
   - 后续可沉淀为 `seed-data.sql`

4. 抽检下一个代表项目：
   - 推荐：`hospital_appointment_system`
   - 理由：它代表“预约/库存/排队”类项目，和外卖、考试差异较大。

5. 最终生成交付说明：
   - 新增或更新 `FINAL_ACCEPTANCE.md`
   - 汇总 10/10 smoke、audit pass、人工抽检结论、已知边界、演示启动方式。

生成时间：2026-06-09 观察者交接版  
依据文件：`AUDIT.md`、`generated_projects/backend_scaffold_summary.json`、`generated_projects/*/build_log.json`、部分生成目录元数据。

【已完成的里程碑】

1. 工厂主程序与基础流水线已成型。
   - `AUDIT.md` 显示核心脚本与模块均存在：`run_batch.py`、`run_assets.py`、`run_single_asset.py`、`run_parse_schema.py`、`run_backend_scaffold.py`、`run_backend_scaffold_all.py`、`run_frontend_scaffold.py`。
   - 工厂核心模块存在：`bishe_factory/engine.py`、`backend_scaffold.py`、`frontend_scaffold.py`、`sql_parser.py`、`asset_engine.py`、`component_extractor.py`、`prompts.py`、`component_prompts.py`。
   - Web 控制台实体文件存在：`web/index.html`、`web/styles.css`、`web/app.js`。

2. 10 个毕设项目的 SQL/schema 物理产物已生成并通过审计。
   - `AUDIT.md` 中 10 个项目均为 `[OK]`，每个项目的 `tables` 与 `schema_tables` 一致。
   - 覆盖项目 slug：`online_exam_system`、`takeout_order_system`、`lost_found_platform`、`dormitory_management_system`、`used_book_trade_system`、`campus_forum_system`、`library_borrow_system`、`student_score_system`、`campus_recruitment_system`、`hospital_appointment_system`。
   - 表规模范围为 10-13 张表，字段规模范围为 116-182 个字段，说明不是空壳 schema。

3. 10 个项目的 Spring Boot 后端脚手架已全部生成并编译成功。
   - `generated_projects/backend_scaffold_summary.json`：`total=10`、`success=10`、`failed=0`、`blocked=0`。
   - 最近 10 个 `build_log.json` 均记录了后端 `mvn.cmd clean compile -q` 成功，`returncode=0`。
   - 后端控制器/Mapper 规模与 schema 匹配：例如 `campus_recruitment_system` 为 13 个 controller 和 13 个 mapper，`online_exam_system` 基础 CRUD 为 11 张表并额外出现统计 controller。

4. 10 个项目的前端骨架已生成。
   - `AUDIT.md` 的 Generated Frontend Scaffolds 显示所有项目均有前端产物，且 `missing=none`。
   - 其中 9 个项目处于 `stage=skeleton`、`views=1`、`build=missing`，代表只有基础壳和入口页，尚未完成全 CRUD 页面与前端构建验证。
   - `online_exam_system` 已推进到 `stage=crud`，前端构建成功。

5. `online_exam_system` 已形成可演示的端到端样板项目。
   - `generated_projects/online_exam_system/build_log.json` 显示后端编译成功、前端 `npm run build` 成功、前后端代理联调成功。
   - 联调证据：前端 preview 可代理 `/api` 到后端，`/api/subject?current=1&size=10` 返回 HTTP 200。
   - 已写入种子数据：`generated_projects/online_exam_system/backend/src/main/resources/db/seed-data.sql`，覆盖 `sys_user`、`student_class`、`subject`、`question`、`question_option`、`exam_paper`、`exam_paper_question`、`exam`、`exam_student`、`exam_record`、`answer_record`。
   - CRUD 冒烟已通过：`subject`、`question`、`exam` 三个关键表完成 create/update/detail/delete/list-after-delete。
   - 前端视图物理文件已达到 15 个，包括基础 CRUD 页、`PaperComposeView.vue`、`ExamPublishView.vue`、`ScoreStatView.vue`。

6. `online_exam_system` 的业务差异化样例已落地。
   - 组卷业务：`POST /api/exam-paper/compose` 已通过验收，证据文件为 `generated_projects/online_exam_system/docs/paper-compose-smoke.json`。
   - 考试发布业务：`POST /api/exam/publish` 已通过验收，证据文件为 `generated_projects/online_exam_system/docs/exam-publish-smoke.json`。
   - 分数统计业务出现新物理证据：`generated_projects/online_exam_system/docs/score-stat-smoke.json`、`ScoreStatView.vue`、`StatController.java`、`ScoreStatService.java`、`ScoreStatServiceImpl.java`、`ExamScoreStatResult.java`。该部分时间晚于 `AUDIT.md`，应视为“已生成并有烟测证据，但还需下一轮审计写回确认”。

7. 业务差异化蓝图已覆盖 10 个项目。
   - `business_blueprints.json` 与 `BUSINESS_BLUEPRINTS.md` 已存在。
   - `AUDIT.md` 显示每个项目均具备 `flows=3`、`non_crud=3`、`pages=4`、`checks=3`。
   - 这为下一阶段按项目批量补业务功能提供了明确接口、页面和验收标准。

8. 通用组件库资产已生成。
   - `AUDIT.md` 显示 8 个组件方向已生成并通过审计：S3/R2 文件上传、JWT 鉴权、Redis 缓存切面、统一返回/异常/分页、RBAC 权限、Excel 导入导出、测试数据生成器、毕设论文文档生成包。
   - 当前状态是“组件素材可用”，尚未观察到这些组件被批量集成进 10 个生成项目。

【当前正在执行的任务卡点】

1. 前端全量 CRUD 仍是主要卡点。
   - 除 `online_exam_system` 外，其余 9 个项目的前端仍是 `stage=skeleton`、`views=1`、`build=missing`。
   - 真实含义：这些项目后端可以编译，但前端还不能作为完整管理系统交付演示。

2. 业务功能落地只完成了一个样板项目的部分闭环。
   - `online_exam_system` 已有组卷、考试发布、分数统计三个业务方向的文件/烟测证据。
   - 其他 9 个项目目前只有业务蓝图，没有观察到对应业务接口、业务页面、烟测证据文件。

3. 最新审计与最新物理文件存在轻微时间差。
   - `AUDIT.md` 更新时间为 2026-06-09 22:21 左右。
   - `ScoreStatView.vue` 与 `score-stat-smoke.json` 时间为 2026-06-09 22:30-22:33，晚于审计。
   - 因此分数统计应在下一轮执行 `audit_project.py` 后再标记为审计确认项。

4. 构建日志覆盖不均衡。
   - 9 个非考试项目的 `build_log.json` 只有 `backend` 段。
   - `online_exam_system` 的 `build_log.json` 覆盖 backend、frontend、integration、seed_data、frontend_fk、crud_smoke、paper_compose_validation、exam_publish_lifecycle，但尚未看到 score-stat 结果写回该日志。

5. 接单交付维度还缺“批量稳定化”。
   - 当前产物足以证明工厂能生成后端和样板前端。
   - 若面向毕设接单，需要把 `online_exam_system` 的增强路径复制到其它项目，并形成统一的构建、烟测、截图/说明文档产物。

【下一阶段执行计划】

1. 先刷新 `online_exam_system` 的最新状态。
   - 模块：`generated_projects/online_exam_system`
   - 重点文件：`StatController.java`、`ScoreStatService.java`、`ScoreStatServiceImpl.java`、`ExamScoreStatResult.java`、`ScoreStatView.vue`、`docs/score-stat-smoke.json`
   - 脚本：`audit_project.py`
   - 目标：把 `GET /api/stat/exam-score` 的统计验收结果纳入 `AUDIT.md` 和 `build_log.json`，让样板项目从“物理文件已出现”变成“审计确认完成”。

2. 批量推进 9 个项目的前端 CRUD。
   - 模块：`bishe_factory/frontend_scaffold.py`
   - 脚本：`run_frontend_scaffold.py --all`
   - 目标项目：`takeout_order_system`、`lost_found_platform`、`dormitory_management_system`、`used_book_trade_system`、`campus_forum_system`、`library_borrow_system`、`student_score_system`、`campus_recruitment_system`、`hospital_appointment_system`
   - 验收口径：每个项目从 `views=1` 提升为按表生成的多视图 CRUD，且前端 `npm run build` 成功并写入各自 `build_log.json`。

3. 按业务蓝图批量补非 CRUD 核心功能。
   - 蓝图文件：`business_blueprints.json`
   - 生成器建议模块：在 `bishe_factory` 下新增或扩展业务增强生成逻辑，优先复用 `frontend_scaffold.py` 与 `backend_scaffold.py` 的命名、路由、请求封装模式。
   - 推荐执行顺序：
     1. `takeout_order_system`：菜单下单、购物车合并、订单状态流转、商家统计。
     2. `library_borrow_system`：借书、续借、还书、预约队列、逾期计算。
     3. `hospital_appointment_system`：号源库存、预约、取消释放、签到队列。
     4. `dormitory_management_system`：床位分配、调宿审核、报修流转、卫生评分。
     5. `student_score_system`：成绩录入审核、GPA、排名、学业预警。
     6. `campus_recruitment_system`：投递、筛选、面试排期、录用决策。
     7. `used_book_trade_system`：议价、交易订单、交接确认、信用评价。
     8. `campus_forum_system`：点赞、举报审核、热度计算、版块治理。
     9. `lost_found_platform`：发布、匹配推荐、认领审核、地点筛选。

4. 补统一演示数据和烟测证据。
   - 参考样板：`generated_projects/online_exam_system/backend/src/main/resources/db/seed-data.sql`
   - 每个项目应补齐：`seed-data.sql`、关键接口 smoke JSON、前后端联调记录、CRUD 冒烟记录。
   - 建议证据目录：`generated_projects/<slug>/docs/`
   - 建议日志写入：`generated_projects/<slug>/build_log.json`

5. 批量集成通用组件，提升“毕设成品感”。
   - 组件来源：`AUDIT.md` 中的 Component Library。
   - 优先级：统一返回/异常/分页、JWT 鉴权、RBAC 权限、Excel 导入导出、测试数据生成器。
   - 落点模块：各项目 `backend` 的 controller/service/config 层，以及前端登录、菜单权限、导入导出按钮。

6. 最后生成交付包级文档。
   - 脚本候选：已有 `run_assets.py`、`run_single_asset.py`、`run_extract_components.py` 可作为素材生成入口。
   - 文档目标：为每个项目生成 README、数据库说明、接口说明、功能截图清单、论文选题亮点、部署步骤。
   - 验收目标：每个项目目录下具备可运行代码、可导入 SQL、可演示账号、可说明业务亮点的文档。

【最终可以实现的效果】

这个项目最终可以成为一个“毕设系统批量生产工厂”，不是只生成模板代码，而是批量产出可运行、可演示、可讲论文设计点的 Vue3 + Spring Boot 项目。

按当前进度，已经可以稳定做到：

1. 输入或维护一批毕设题目。
2. 自动生成数据库 schema 与 SQL。
3. 自动生成 Spring Boot 后端 CRUD 项目。
4. 自动编译验证后端。
5. 为至少一个样板项目生成完整前端 CRUD、种子数据、前后端联调与业务功能验收证据。

如果按下一阶段计划补完，最终接单交付能力可以达到：

1. 每个题目交付一个独立的 Vue3 + Spring Boot + MySQL 项目目录。
2. 每个项目具备 10 张以上业务表、完整 CRUD、分页列表、表单新增编辑、详情、逻辑删除。
3. 每个项目至少具备 2-3 个区别于通用 CRUD 的核心业务流程，例如在线考试的组卷发布、图书系统的借还预约、外卖系统的下单配送、医院系统的号源预约。
4. 每个项目有可导入的初始化 SQL 和演示数据，便于本地启动后直接展示。
5. 每个项目有构建日志、烟测证据和功能文档，便于交付给学生、用于答辩演示、撰写论文系统设计章节。
6. 工厂自身可以继续扩展题库、组件库和业务蓝图，从“一次生成 10 个项目”扩展到更多毕设选题。

现实边界也需要明确：当前还不是“所有项目都完整交付”的状态。真实状态是后端批量生成已经打通，`online_exam_system` 已经成为业务增强样板，其余 9 个项目需要继续补前端 CRUD、业务流、种子数据、烟测和文档，之后才适合作为成品项目批量接单交付。
