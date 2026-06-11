from __future__ import annotations

import csv
import json
import re
import textwrap
from pathlib import Path
from typing import Any


DOC_ROOT_README = "README.md"
DOC_START_HERE = "00-先看我-启动说明.md"
DOC_ENV = "docs/01-电脑环境准备-Windows.md"
DOC_DB = "docs/02-导入数据库.md"
DOC_BACKEND = "docs/03-启动后端.md"
DOC_FRONTEND = "docs/04-启动前端.md"
DOC_ACCOUNTS = "docs/05-演示账号和功能入口.md"
DOC_FAQ = "docs/06-常见问题排查.md"
DOC_STRUCTURE = "docs/07-项目结构说明.md"
DOC_CHECKLIST = "docs/08-交付验收清单.md"
DOC_BUILD = "docs/BUILD_AND_AUDIT_REPORT.md"
DOC_ORDER = "docs/ORDER_INFO_READABLE.md"

SCRIPT_CHECK_ENV = "scripts/check-env.bat"
SCRIPT_START_BACKEND = "scripts/start-backend.bat"
SCRIPT_START_FRONTEND = "scripts/start-frontend.bat"

GENERATED_RELATIVE_FILES = [
    DOC_START_HERE,
    DOC_ROOT_README,
    DOC_ENV,
    DOC_DB,
    DOC_BACKEND,
    DOC_FRONTEND,
    DOC_ACCOUNTS,
    DOC_FAQ,
    DOC_STRUCTURE,
    DOC_CHECKLIST,
    DOC_BUILD,
    DOC_ORDER,
    SCRIPT_CHECK_ENV,
    SCRIPT_START_BACKEND,
    SCRIPT_START_FRONTEND,
]


def _read_json(path: Path) -> dict[str, Any]:
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return {}


def _read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        return path.read_text(encoding="utf-8", errors="ignore")


def _write_markdown(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(textwrap.dedent(content).strip() + "\n", encoding="utf-8")


def _write_bat(path: Path, lines: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\r\n".join(lines) + "\r\n", encoding="utf-8")


def _rel(package_root: Path, path: Path | None) -> str:
    if path is None:
        return "未找到"
    try:
        return str(path.relative_to(package_root)).replace("\\", "/")
    except ValueError:
        return str(path)


def _json_value(data: dict[str, Any], *keys: str) -> Any:
    current: Any = data
    for key in keys:
        if not isinstance(current, dict):
            return None
        current = current.get(key)
    return current


def _env_default(text: str, name: str, fallback: str) -> str:
    match = re.search(r"\$\{" + re.escape(name) + r":([^}]+)\}", text)
    if match:
        return match.group(1).strip()
    return fallback


def _detect_runtime_defaults(application_text: str, manifest: dict[str, Any], package_root: Path) -> dict[str, str]:
    slug = str(manifest.get("slug") or package_root.name)
    db_name = _env_default(application_text, "DB_NAME", slug)
    return {
        "server_port": _env_default(application_text, "SERVER_PORT", "8080"),
        "db_host": _env_default(application_text, "DB_HOST", "localhost"),
        "db_port": _env_default(application_text, "DB_PORT", "3306"),
        "db_name": db_name,
        "db_username": _env_default(application_text, "DB_USERNAME", "root"),
        "db_password": _env_default(application_text, "DB_PASSWORD", "root"),
    }


def _load_context(
    package_root: Path,
    order: dict[str, Any] | None,
    delivery: dict[str, Any] | None,
) -> dict[str, Any]:
    manifest_path = package_root / "manifest.json"
    build_log_path = package_root / "build_log.json"
    order_info_path = package_root / "order-info.json"
    delivery_info_path = package_root / "delivery-info.json"
    pipeline_info_path = package_root / "pipeline-info.json"

    manifest = _read_json(manifest_path) if manifest_path.exists() else {}
    build_log = _read_json(build_log_path) if build_log_path.exists() else {}
    loaded_order = dict(order or {})
    loaded_delivery = dict(delivery or {})
    if not loaded_order and order_info_path.exists():
        loaded_order = _read_json(order_info_path)
    if not loaded_delivery and delivery_info_path.exists():
        loaded_delivery = _read_json(delivery_info_path)
    if not loaded_delivery and isinstance(manifest.get("delivery"), dict):
        loaded_delivery = dict(manifest.get("delivery") or {})
    pipeline_info = _read_json(pipeline_info_path) if pipeline_info_path.exists() else {}

    app_yml = package_root / "backend" / "src" / "main" / "resources" / "application.yml"
    init_sql = package_root / "backend" / "src" / "main" / "resources" / "db" / "init-db.sql"
    seed_candidates = [
        package_root / "backend" / "src" / "main" / "resources" / "db" / "seed-data.sql",
        package_root / "backend" / "src" / "main" / "resources" / "db" / "demo-seed.sql",
    ]
    seed_paths = [path for path in seed_candidates if path.exists()]
    frontend_package = package_root / "frontend" / "package.json"
    backend_pom = package_root / "backend" / "pom.xml"
    frontend_router = package_root / "frontend" / "src" / "router" / "index.ts"

    application_text = _read_text(app_yml) if app_yml.exists() else ""
    runtime = _detect_runtime_defaults(application_text, manifest, package_root)

    order_status = str(loaded_order.get("status") or "").lower()
    pipeline_status = str(pipeline_info.get("status") or "").lower()
    critical_missing: list[str] = []
    if not (package_root / "backend").exists():
        critical_missing.append("backend/ 目录")
    elif not backend_pom.exists():
        critical_missing.append("backend/pom.xml")
    if not app_yml.exists():
        critical_missing.append("backend/src/main/resources/application.yml")
    if not init_sql.exists():
        critical_missing.append("backend/src/main/resources/db/init-db.sql")
    if not (package_root / "frontend").exists():
        critical_missing.append("frontend/ 目录")
    elif not frontend_package.exists():
        critical_missing.append("frontend/package.json")

    is_failed = order_status == "failed" or pipeline_status == "failed"
    runnable = not is_failed and not critical_missing
    project_name = (
        str(loaded_order.get("project_name") or "").strip()
        or str(loaded_delivery.get("project_name") or "").strip()
        or str(manifest.get("system_name") or "").strip()
        or str(manifest.get("topic") or "").strip()
        or package_root.name
    )
    slug = str(manifest.get("slug") or loaded_delivery.get("source_project_slug") or loaded_order.get("source_project_slug") or package_root.name)

    return {
        "package_root": package_root,
        "manifest": manifest,
        "build_log": build_log,
        "order": loaded_order,
        "delivery": loaded_delivery,
        "pipeline_info": pipeline_info,
        "paths": {
            "manifest": manifest_path if manifest_path.exists() else None,
            "build_log": build_log_path if build_log_path.exists() else None,
            "application_yml": app_yml if app_yml.exists() else None,
            "init_sql": init_sql if init_sql.exists() else None,
            "seed_paths": seed_paths,
            "frontend_package": frontend_package if frontend_package.exists() else None,
            "backend_pom": backend_pom if backend_pom.exists() else None,
            "frontend_router": frontend_router if frontend_router.exists() else None,
        },
        "runtime": runtime,
        "project_name": project_name,
        "slug": slug,
        "runnable": runnable,
        "is_failed": is_failed,
        "critical_missing": critical_missing,
    }


def _failure_reason_text(ctx: dict[str, Any]) -> str:
    reasons: list[str] = []
    order = ctx["order"]
    pipeline_info = ctx["pipeline_info"]
    if str(order.get("status") or "").lower() == "failed":
        reasons.append("订单状态为 failed")
    if str(pipeline_info.get("status") or "").lower() == "failed":
        reasons.append(f"流水线状态为 failed: {pipeline_info.get('error') or '未记录具体错误'}")
    reasons.extend(ctx["critical_missing"])
    if not reasons:
        reasons.append("交付包结构不完整")
    return "；".join(reasons)


def _status_block(ctx: dict[str, Any]) -> str:
    if ctx["runnable"]:
        return (
            "本包是可运行源码包。请按本文档顺序完成 Windows 环境准备、数据库导入、backend 启动、"
            "frontend 启动。"
        )
    return (
        "重要：本包不是可运行源码包。请不要按正常项目启动。"
        f"原因：{_failure_reason_text(ctx)}。"
        "此包主要用于交付方排查或说明生成失败原因。"
    )


def _db_sql_lines(ctx: dict[str, Any]) -> str:
    paths = ctx["paths"]
    seed_paths = paths["seed_paths"]
    lines = [f"- 建表 SQL: `{_rel(ctx['package_root'], paths['init_sql'])}`"]
    if seed_paths:
        for seed_path in seed_paths:
            lines.append(f"- 演示数据 SQL: `{_rel(ctx['package_root'], seed_path)}`")
    else:
        lines.append("- 演示数据 SQL: 未找到，导入后可能没有演示账号或示例数据")
    return "\n".join(lines)


def _route_entries(ctx: dict[str, Any]) -> list[tuple[str, str]]:
    router_path = ctx["paths"]["frontend_router"]
    if not router_path:
        return []
    text = _read_text(router_path)
    entries: list[tuple[str, str]] = []
    for block_match in re.finditer(r"\{(.*?)\}", text, flags=re.S):
        block = block_match.group(1)
        path_match = re.search(r"path:\s*['\"]([^'\"]+)['\"]", block)
        name_match = re.search(r"name:\s*['\"]([^'\"]+)['\"]", block)
        if path_match:
            entries.append((path_match.group(1), name_match.group(1) if name_match else ""))
    return entries[:30]


def _role_name(value: str) -> str:
    return {"1": "管理员", "2": "教师", "3": "学生"}.get(value.strip(), f"角色 {value.strip()}")


def _parse_sql_tuple(line: str) -> list[str]:
    item = line.strip().rstrip(",;")
    if not item.startswith("(") or not item.endswith(")"):
        return []
    inner = item[1:-1]
    try:
        return next(csv.reader([inner], delimiter=",", quotechar="'", skipinitialspace=True))
    except csv.Error:
        return []


def _extract_demo_accounts(ctx: dict[str, Any]) -> list[dict[str, str]]:
    accounts: list[dict[str, str]] = []
    for seed_path in ctx["paths"]["seed_paths"]:
        text = _read_text(seed_path)
        match = re.search(r"INSERT\s+INTO\s+`?sys_user`?.*?VALUES\s*(.*?)(?:ON\s+DUPLICATE|;)", text, flags=re.I | re.S)
        if not match:
            continue
        for raw_line in match.group(1).splitlines():
            values = _parse_sql_tuple(raw_line)
            if len(values) >= 9:
                accounts.append(
                    {
                        "role": _role_name(values[7]),
                        "username": values[1].strip(),
                        "password": values[2].strip(),
                        "name": values[3].strip(),
                    }
                )
        if accounts:
            break
    return accounts[:8]


def _account_table(ctx: dict[str, Any]) -> str:
    accounts = _extract_demo_accounts(ctx)
    if not accounts:
        return (
            "未自动识别到演示账号。请打开演示数据 SQL，查看 `sys_user` 表的 `username` 和 `password` 字段：\n\n"
            + "\n".join(f"- `{_rel(ctx['package_root'], path)}`" for path in ctx["paths"]["seed_paths"])
        )
    lines = ["| 角色 | 账号 | 密码 | 姓名/备注 |", "| --- | --- | --- | --- |"]
    for account in accounts:
        lines.append(
            f"| {account['role']} | `{account['username']}` | `{account['password']}` | {account['name'] or '-'} |"
        )
    return "\n".join(lines)


def _route_table(ctx: dict[str, Any]) -> str:
    entries = _route_entries(ctx)
    if not entries:
        return "未自动识别到前端路由。启动 frontend 后请先访问首页 `http://127.0.0.1:5173/`。"
    lines = ["| 页面入口 | 说明 |", "| --- | --- |"]
    for path, name in entries:
        url = f"http://127.0.0.1:5173{path}"
        label = name or path
        lines.append(f"| `{url}` | {label} |")
    return "\n".join(lines)


def _build_status_table(ctx: dict[str, Any]) -> str:
    build_log = ctx["build_log"]
    if not build_log:
        return "未找到 `build_log.json`，本包没有可读取的自动构建记录。"
    lines = ["| 模块 | 状态 | 命令 | returncode | 备注 |", "| --- | --- | --- | --- | --- |"]
    for key, value in build_log.items():
        if not isinstance(value, dict):
            continue
        status = str(value.get("status") or value.get("result") or "未记录")
        command = str(value.get("command") or "-").replace("\n", " ")[:120]
        returncode = str(value.get("returncode") if value.get("returncode") is not None else "-")
        note = str(value.get("note") or value.get("result") or value.get("error") or "-").replace("\n", " ")[:160]
        lines.append(f"| `{key}` | {status} | `{command}` | {returncode} | {note} |")
    return "\n".join(lines) if len(lines) > 2 else "build_log.json 存在，但没有识别到模块状态。"


def _script_failure_lines(ctx: dict[str, Any]) -> list[str]:
    reason = _failure_reason_text(ctx)
    return [
        "@echo off",
        "chcp 65001 >nul",
        "echo 此交付包不是可运行源码包。",
        f"echo 原因：{reason}",
        "echo 请把这个窗口截图发给交付方确认。",
        "pause",
        "exit /b 1",
    ]


def _write_scripts(ctx: dict[str, Any]) -> None:
    package_root = ctx["package_root"]
    _write_bat(
        package_root / SCRIPT_CHECK_ENV,
        [
            "@echo off",
            "chcp 65001 >nul",
            "echo ===== Windows 环境检查 =====",
            "echo.",
            "echo [1/4] Java / JDK 17",
            "where java",
            "if errorlevel 1 (echo [缺失] 没有在 PATH 中找到 java) else (java -version)",
            "echo.",
            "echo [2/4] Maven",
            "where mvn",
            "if errorlevel 1 (echo [缺失] 没有在 PATH 中找到 mvn) else (mvn -version)",
            "echo.",
            "echo [3/4] Node.js",
            "where node",
            "if errorlevel 1 (echo [缺失] 没有在 PATH 中找到 node) else (node --version)",
            "echo.",
            "echo [4/4] npm",
            "where npm",
            "if errorlevel 1 (echo [缺失] 没有在 PATH 中找到 npm) else (npm --version)",
            "echo.",
            "echo 如果上面有 [缺失]，请先按 docs\\01-电脑环境准备-Windows.md 配置。",
            "pause",
        ],
    )

    if not ctx["runnable"]:
        _write_bat(package_root / SCRIPT_START_BACKEND, _script_failure_lines(ctx))
        _write_bat(package_root / SCRIPT_START_FRONTEND, _script_failure_lines(ctx))
        return

    _write_bat(
        package_root / SCRIPT_START_BACKEND,
        [
            "@echo off",
            "chcp 65001 >nul",
            'cd /d "%~dp0..\\backend"',
            "if errorlevel 1 (echo 无法进入 backend 目录 & pause & exit /b 1)",
            'if not exist "pom.xml" (echo backend\\pom.xml 不存在，无法启动后端 & pause & exit /b 1)',
            "echo 正在启动 backend（后端，负责数据和业务接口）...",
            "echo 如果数据库密码不是 application.yml 中的默认值，请先修改 application.yml。",
            "mvn spring-boot:run",
            "if errorlevel 1 (",
            "  echo 后端启动失败。请查看上方报错，并对照 docs\\06-常见问题排查.md。",
            ") else (",
            "  echo 后端命令已结束。",
            ")",
            "pause",
        ],
    )
    _write_bat(
        package_root / SCRIPT_START_FRONTEND,
        [
            "@echo off",
            "chcp 65001 >nul",
            'cd /d "%~dp0..\\frontend"',
            "if errorlevel 1 (echo 无法进入 frontend 目录 & pause & exit /b 1)",
            'if not exist "package.json" (echo frontend\\package.json 不存在，无法启动前端 & pause & exit /b 1)',
            "echo 正在安装 frontend 依赖（首次运行会比较慢）...",
            "npm install",
            "if errorlevel 1 (",
            "  echo npm install 失败。请检查 Node.js/npm 和网络。",
            "  pause",
            "  exit /b 1",
            ")",
            "echo 正在启动 frontend（前端，负责浏览器页面）...",
            "npm run dev",
            "if errorlevel 1 (",
            "  echo 前端启动失败。请查看上方报错，并对照 docs\\06-常见问题排查.md。",
            ") else (",
            "  echo 前端命令已结束。",
            ")",
            "pause",
        ],
    )


def _write_start_here(ctx: dict[str, Any]) -> None:
    package_root = ctx["package_root"]
    runtime = ctx["runtime"]
    _write_markdown(
        package_root / DOC_START_HERE,
        f"""
        # 先看我：Windows 启动说明

        项目名称：{ctx['project_name']}

        {_status_block(ctx)}

        ## 先解释 4 个专业词

        - backend：后端，负责数据和业务接口，本包路径是 `backend/`。
        - frontend：前端，负责浏览器页面，本包路径是 `frontend/`。
        - database/MySQL：数据库，用来保存项目数据。
        - dependency/npm/Maven：依赖工具，项目首次运行前需要下载 Java 或前端依赖。

        ## 正常源码包的启动顺序

        1. 解压到简单路径，例如 `D:\\bishe-delivery\\{ctx['slug']}`。不要放在微信/QQ 临时目录，也尽量避免带空格的路径。
        2. 准备 Windows 环境：JDK 17、Maven、Node.js、npm、MySQL。可以双击 `scripts\\check-env.bat` 检查。
        3. 导入 database SQL：
           - 建表 SQL: `{_rel(package_root, ctx['paths']['init_sql'])}`
           - 演示数据 SQL: `{', '.join(_rel(package_root, path) for path in ctx['paths']['seed_paths']) or '未找到'}`
        4. 检查 `backend\\src\\main\\resources\\application.yml`，数据库默认连接是 `{runtime['db_host']}:{runtime['db_port']}/{runtime['db_name']}`，账号 `{runtime['db_username']}`。
        5. 启动 backend：双击 `scripts\\start-backend.bat`，成功后默认地址是 `http://127.0.0.1:{runtime['server_port']}`。
        6. 启动 frontend：双击 `scripts\\start-frontend.bat`，成功后浏览器访问 `http://127.0.0.1:5173/`。

        ## 文档阅读顺序

        - `docs/01-电脑环境准备-Windows.md`
        - `docs/02-导入数据库.md`
        - `docs/03-启动后端.md`
        - `docs/04-启动前端.md`
        - `docs/05-演示账号和功能入口.md`
        - `docs/06-常见问题排查.md`

        如果本文件顶部提示“不是可运行源码包”，请优先把 `docs/BUILD_AND_AUDIT_REPORT.md` 和错误截图发给交付方。
        """,
    )


def _write_readme(ctx: dict[str, Any]) -> None:
    package_root = ctx["package_root"]
    _write_markdown(
        package_root / DOC_ROOT_README,
        f"""
        # {ctx['project_name']}

        {_status_block(ctx)}

        这是一个 Windows 客户交付包。它包含项目源码、启动脚本、数据库 SQL、构建记录和交付验收清单。

        ## 快速入口

        - 第一次打开请先看：`{DOC_START_HERE}`
        - 环境检查脚本：`{SCRIPT_CHECK_ENV}`
        - 后端启动脚本：`{SCRIPT_START_BACKEND}`
        - 前端启动脚本：`{SCRIPT_START_FRONTEND}`
        - 构建审计记录：`{DOC_BUILD}`
        - 订单可读信息：`{DOC_ORDER}`

        ## 目录概览

        - `backend/`: Spring Boot backend 源码。
        - `frontend/`: Vue 3 frontend 源码。
        - `backend/src/main/resources/db/`: database SQL 文件。
        - `docs/`: 面向客户的中文操作文档。
        - `scripts/`: Windows `.bat` 辅助脚本。

        交付包不包含 `node_modules/`、`target/`、`dist/` 等本机缓存目录，首次运行需要按文档安装依赖。
        """,
    )


def _write_env_doc(ctx: dict[str, Any]) -> None:
    package_root = ctx["package_root"]
    _write_markdown(
        package_root / DOC_ENV,
        f"""
        # 01 电脑环境准备 - Windows

        这一步的目的是让电脑具备运行 backend、frontend 和 MySQL database 的基础工具。

        ## 需要安装的软件

        - JDK 17：运行 Spring Boot backend。
        - Maven 3.8 或更高版本：下载 Java dependency 并启动 backend。
        - Node.js 18 或更高版本：运行 Vue 3 frontend。
        - npm：随 Node.js 一起安装，用来下载 frontend dependency。
        - MySQL 8.0：保存项目数据。

        ## 检查方式

        1. 在项目根目录双击 `scripts\\check-env.bat`。
        2. 如果看到 Java、Maven、Node.js、npm 的版本号，说明 PATH 基本配置正确。
        3. 如果某一项显示 `[缺失]`，请安装对应软件，安装后重新打开一个 PowerShell 窗口再检查。

        ## PowerShell 手动检查命令

        ```powershell
        java -version
        mvn -version
        node --version
        npm --version
        mysql --version
        ```

        ## 解压路径建议

        建议把 zip 解压到 `D:\\bishe-delivery\\{ctx['slug']}`。路径越简单越好，避免空格、特殊符号和太长的中文路径。
        """,
    )


def _write_db_doc(ctx: dict[str, Any]) -> None:
    package_root = ctx["package_root"]
    runtime = ctx["runtime"]
    seed_paths = ctx["paths"]["seed_paths"]
    seed_commands = "\n".join(
        f'cmd /c "mysql -u {runtime["db_username"]} -p {runtime["db_name"]} < {_rel(package_root, seed_path).replace("/", "\\\\")}"'
        for seed_path in seed_paths
    ) or "# 未找到演示数据 SQL，可跳过此步"
    _write_markdown(
        package_root / DOC_DB,
        f"""
        # 02 导入数据库

        这一步的目的是把项目需要的表结构和演示数据导入 MySQL database。

        ## SQL 文件位置

        {_db_sql_lines(ctx)}

        ## 创建数据库

        在项目根目录打开 PowerShell，执行：

        ```powershell
        mysql -u {runtime['db_username']} -p -e "CREATE DATABASE IF NOT EXISTS {runtime['db_name']} DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;"
        ```

        提示输入密码时，输入你的 MySQL 密码。密码输入时窗口可能不显示字符，这是正常现象。

        ## 导入建表 SQL

        ```powershell
        cmd /c "mysql -u {runtime['db_username']} -p {runtime['db_name']} < {_rel(package_root, ctx['paths']['init_sql']).replace('/', '\\')}"
        ```

        ## 导入演示数据 SQL

        ```powershell
        {seed_commands}
        ```

        ## 修改后端数据库连接

        如果你的 MySQL 账号或密码不是 `{runtime['db_username']}` / `{runtime['db_password']}`，只需要修改这个文件：

        `backend\\src\\main\\resources\\application.yml`

        常见需要改的值：

        - `DB_USERNAME` 默认值：MySQL 用户名。
        - `DB_PASSWORD` 默认值：MySQL 密码。
        - `DB_NAME` 默认值：数据库名，当前建议使用 `{runtime['db_name']}`。

        ## 成功表现

        - 命令执行完成后没有出现 `ERROR`。
        - 用 MySQL 工具查看 `{runtime['db_name']}`，能看到多张业务表。
        - 如果导入了演示数据，`sys_user` 表中能看到演示账号。
        """,
    )


def _write_backend_doc(ctx: dict[str, Any]) -> None:
    package_root = ctx["package_root"]
    runtime = ctx["runtime"]
    extra = ""
    if not ctx["runnable"]:
        extra = f"\n\n> 本包不是可运行源码包，原因：{_failure_reason_text(ctx)}。下面步骤仅供交付方排查参考。"
    _write_markdown(
        package_root / DOC_BACKEND,
        f"""
        # 03 启动后端 backend

        backend 是后端，负责数据和业务接口。启动前必须先导入 MySQL database。
        {extra}

        ## 推荐方式：双击脚本

        1. 打开项目根目录。
        2. 双击 `scripts\\start-backend.bat`。
        3. 窗口不要关闭。backend 运行时，这个窗口会一直占用。

        ## PowerShell 手动方式

        ```powershell
        Set-Location .\\backend
        mvn spring-boot:run
        ```

        ## 成功表现

        - 窗口中出现 `Started`、`Tomcat started` 或类似成功信息。
        - 默认访问地址：`http://127.0.0.1:{runtime['server_port']}`。
        - 这个窗口保持打开，说明 backend 正在运行。

        ## 常见失败

        - `mvn 不是内部或外部命令`：Maven 没有配置 PATH。
        - `java version` 不对：请安装 JDK 17 并配置 JAVA_HOME。
        - `Access denied for user`：`application.yml` 中 MySQL 账号或密码不正确。
        - `Unknown database`：还没有按 `docs/02-导入数据库.md` 创建数据库。
        - `Port 8080 was already in use`：8080 端口被占用，关闭占用程序或修改 `SERVER_PORT` 默认值。
        """,
    )


def _write_frontend_doc(ctx: dict[str, Any]) -> None:
    package_root = ctx["package_root"]
    extra = ""
    if not ctx["runnable"]:
        extra = f"\n\n> 本包不是可运行源码包，原因：{_failure_reason_text(ctx)}。下面步骤仅供交付方排查参考。"
    _write_markdown(
        package_root / DOC_FRONTEND,
        f"""
        # 04 启动前端 frontend

        frontend 是前端，负责浏览器页面。启动 frontend 前，请先让 backend 保持运行。
        {extra}

        ## 推荐方式：双击脚本

        1. 打开项目根目录。
        2. 双击 `scripts\\start-frontend.bat`。
        3. 第一次运行会执行 `npm install`，需要等待依赖下载完成。
        4. 看到 `Local: http://127.0.0.1:5173/` 后，用浏览器打开该地址。

        ## PowerShell 手动方式

        ```powershell
        Set-Location .\\frontend
        npm install
        npm run dev
        ```

        ## 成功表现

        - PowerShell 中出现 `Local: http://127.0.0.1:5173/`。
        - 浏览器能打开页面。
        - 页面中的列表、查询、新增、编辑等操作不会一直报网络错误。

        ## 常见失败

        - `npm 不是内部或外部命令`：Node.js/npm 没有安装或 PATH 未生效。
        - `npm install` 很慢：通常是网络原因，可以换网络后重试。
        - 页面能打开但数据加载失败：backend 没有启动，或 database 没导入。
        - 端口 5173 被占用：关闭旧的 frontend 窗口后重试。
        """,
    )


def _write_accounts_doc(ctx: dict[str, Any]) -> None:
    package_root = ctx["package_root"]
    _write_markdown(
        package_root / DOC_ACCOUNTS,
        f"""
        # 05 演示账号和功能入口

        这一步用于验收项目是否能登录、打开页面并操作基础功能。

        ## 演示账号

        {_account_table(ctx)}

        如果页面没有登录入口，说明当前前端是直接进入业务页面的演示版本，可以直接访问下面功能入口。

        ## 功能入口

        启动 frontend 后，优先访问：

        `{f"http://127.0.0.1:5173/"}`

        自动识别到的页面入口：

        {_route_table(ctx)}

        ## 建议验收动作

        1. 打开首页。
        2. 进入一个业务列表页面。
        3. 尝试查询、新增、编辑、删除或查看详情。
        4. 如果是考试/订单/预约等项目，再进入核心业务页面完成一次核心流程演示。
        """,
    )


def _write_faq_doc(ctx: dict[str, Any]) -> None:
    package_root = ctx["package_root"]
    runtime = ctx["runtime"]
    _write_markdown(
        package_root / DOC_FAQ,
        f"""
        # 06 常见问题排查

        ## 1. 双击脚本后一闪而过

        本包脚本末尾都有 `pause`。如果仍然一闪而过，请在项目根目录打开 PowerShell，手动执行脚本：

        ```powershell
        .\\scripts\\check-env.bat
        .\\scripts\\start-backend.bat
        .\\scripts\\start-frontend.bat
        ```

        ## 2. Maven 或 npm 下载依赖失败

        这是 dependency 下载失败。先确认网络可用，再重新执行脚本。不要手动删除源码文件。

        ## 3. backend 报数据库连接失败

        检查 `backend\\src\\main\\resources\\application.yml`：

        - 数据库名应为 `{runtime['db_name']}`，或者与你实际创建的 database 一致。
        - MySQL 地址默认 `{runtime['db_host']}:{runtime['db_port']}`。
        - 用户名和密码要与本机 MySQL 一致。

        ## 4. 页面打开但列表没有数据

        常见原因是只导入了建表 SQL，没有导入演示数据 SQL。请重新阅读 `docs/02-导入数据库.md`。

        ## 5. 页面显示 network error / 404 / 500

        - 先确认 backend 窗口还在运行。
        - 确认 frontend 是通过 `npm run dev` 启动。
        - 500 通常是后端或数据库报错，请看 backend 窗口的红色错误信息。

        ## 6. 端口被占用

        - backend 默认端口：`{runtime['server_port']}`。
        - frontend 默认端口：`5173`。
        - 关闭旧窗口后重试，或者联系交付方调整端口。

        ## 7. 本包提示不是可运行源码包

        请不要继续尝试启动。把 `docs/BUILD_AND_AUDIT_REPORT.md`、`pipeline-info.json` 或 `order-info.json` 发给交付方。
        """,
    )


def _write_structure_doc(ctx: dict[str, Any]) -> None:
    package_root = ctx["package_root"]
    _write_markdown(
        package_root / DOC_STRUCTURE,
        f"""
        # 07 项目结构说明

        ## 关键目录

        - `backend/`: Spring Boot backend 源码。
        - `backend/src/main/resources/application.yml`: 数据库连接和端口配置。
        - `backend/src/main/resources/db/`: database SQL 文件。
        - `backend/src/main/java/`: Java 业务代码。
        - `frontend/`: Vue 3 frontend 源码。
        - `frontend/src/views/`: 页面文件。
        - `frontend/src/api/`: 前端 API 请求文件。
        - `docs/`: 中文交付文档。
        - `scripts/`: Windows 辅助脚本。

        ## 自动检测到的文件

        - manifest: `{_rel(package_root, ctx['paths']['manifest'])}`
        - build_log: `{_rel(package_root, ctx['paths']['build_log'])}`
        - application.yml: `{_rel(package_root, ctx['paths']['application_yml'])}`
        - init-db.sql: `{_rel(package_root, ctx['paths']['init_sql'])}`
        - seed/demo SQL: `{', '.join(_rel(package_root, path) for path in ctx['paths']['seed_paths']) or '未找到'}`
        - frontend package.json: `{_rel(package_root, ctx['paths']['frontend_package'])}`

        ## 不建议修改的内容

        零基础客户只建议修改 `backend\\src\\main\\resources\\application.yml` 中的数据库连接值。其他源码文件如需调整，请联系交付方。
        """,
    )


def _write_checklist_doc(ctx: dict[str, Any]) -> None:
    package_root = ctx["package_root"]
    _write_markdown(
        package_root / DOC_CHECKLIST,
        f"""
        # 08 交付验收清单

        ## 包状态

        - 可运行源码包：{"是" if ctx["runnable"] else "否"}
        - 状态说明：{_status_block(ctx)}

        ## 客户验收步骤

        - [ ] zip 已解压到简单路径，例如 `D:\\bishe-delivery\\{ctx['slug']}`。
        - [ ] `scripts\\check-env.bat` 能看到 Java、Maven、Node.js、npm 版本。
        - [ ] MySQL database 已创建。
        - [ ] 建表 SQL 已导入。
        - [ ] 演示数据 SQL 已导入。
        - [ ] `application.yml` 中数据库账号密码正确。
        - [ ] backend 能启动并保持运行。
        - [ ] frontend 能启动并显示 `http://127.0.0.1:5173/`。
        - [ ] 浏览器能打开首页。
        - [ ] 至少一个业务列表页面能正常加载数据。
        - [ ] 至少完成一次新增/编辑/查询/删除或核心业务流程演示。

        ## 交付方自检

        - [ ] `README.md` 存在。
        - [ ] `{DOC_START_HERE}` 存在。
        - [ ] `docs/` 下的 01-08 文档存在。
        - [ ] `docs/BUILD_AND_AUDIT_REPORT.md` 存在。
        - [ ] `docs/ORDER_INFO_READABLE.md` 存在。
        - [ ] `scripts/check-env.bat`、`scripts/start-backend.bat`、`scripts/start-frontend.bat` 存在。
        """,
    )


def _write_build_doc(ctx: dict[str, Any]) -> None:
    package_root = ctx["package_root"]
    _write_markdown(
        package_root / DOC_BUILD,
        f"""
        # Build And Audit Report

        本文件汇总交付包中可读取的构建和审计信息，方便客户或交付方判断包是否完整。

        ## 包状态

        - 可运行源码包：{"是" if ctx["runnable"] else "否"}
        - 失败/不完整原因：{_failure_reason_text(ctx) if not ctx["runnable"] else "无"}

        ## 关键文件检测

        - manifest.json: `{_rel(package_root, ctx['paths']['manifest'])}`
        - build_log.json: `{_rel(package_root, ctx['paths']['build_log'])}`
        - backend application.yml: `{_rel(package_root, ctx['paths']['application_yml'])}`
        - database init SQL: `{_rel(package_root, ctx['paths']['init_sql'])}`
        - database seed/demo SQL: `{', '.join(_rel(package_root, path) for path in ctx['paths']['seed_paths']) or '未找到'}`
        - frontend package.json: `{_rel(package_root, ctx['paths']['frontend_package'])}`

        ## build_log 摘要

        {_build_status_table(ctx)}

        ## pipeline 摘要

        ```json
        {json.dumps(ctx['pipeline_info'], ensure_ascii=False, indent=2) if ctx['pipeline_info'] else '{}'}
        ```
        """,
    )


def _write_order_doc(ctx: dict[str, Any]) -> None:
    package_root = ctx["package_root"]
    order = ctx["order"]
    delivery = ctx["delivery"]
    manifest = ctx["manifest"]
    _write_markdown(
        package_root / DOC_ORDER,
        f"""
        # Order Info Readable

        ## 项目信息

        - 项目名称：{ctx['project_name']}
        - 项目 slug：{ctx['slug']}
        - manifest system_name：{manifest.get('system_name') or '未记录'}
        - manifest topic：{manifest.get('topic') or '未记录'}

        ## 订单信息

        - order_id：{order.get('order_id') or '未记录'}
        - kind：{order.get('kind') or '未记录'}
        - status：{order.get('status') or '未记录'}
        - customer_name：{order.get('customer_name') or delivery.get('customer_name') or '未记录'}
        - project_name：{order.get('project_name') or delivery.get('project_name') or '未记录'}
        - source_project_slug：{order.get('source_project_slug') or delivery.get('source_project_slug') or '未记录'}
        - created_at：{order.get('created_at') or delivery.get('created_at') or '未记录'}

        ## 交付信息

        - export_id：{delivery.get('export_id') or '未记录'}
        - contact：{delivery.get('contact') or order.get('contact') or '未记录'}
        - notes：{order.get('notes') or delivery.get('notes') or '无'}

        ## 原始记录文件

        - `order-info.json`
        - `delivery-info.json`
        - `manifest.json`
        - `build_log.json`
        """,
    )


def write_delivery_docs(
    package_root: Path,
    order: dict[str, Any] | None = None,
    delivery: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Write Windows customer-facing delivery docs into a packaged project."""

    root = Path(package_root).resolve()
    if not root.exists() or not root.is_dir():
        raise FileNotFoundError(f"package_root not found: {package_root}")

    ctx = _load_context(root, order=order, delivery=delivery)
    _write_start_here(ctx)
    _write_readme(ctx)
    _write_env_doc(ctx)
    _write_db_doc(ctx)
    _write_backend_doc(ctx)
    _write_frontend_doc(ctx)
    _write_accounts_doc(ctx)
    _write_faq_doc(ctx)
    _write_structure_doc(ctx)
    _write_checklist_doc(ctx)
    _write_build_doc(ctx)
    _write_order_doc(ctx)
    _write_scripts(ctx)

    return {
        "status": "written",
        "runnable": ctx["runnable"],
        "is_failed": ctx["is_failed"],
        "critical_missing": ctx["critical_missing"],
        "generated_files": GENERATED_RELATIVE_FILES,
    }
