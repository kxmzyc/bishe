from __future__ import annotations

import hashlib
import html
import json
import re
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any

from bishe_factory.config import ROOT_DIR
from bishe_factory.order_manager import create_delivery_order


GENERATED_DIR = ROOT_DIR / "generated_projects"
CUSTOMIZED_DIR = ROOT_DIR / "customized_projects"
IGNORED_DIRS = {
    ".git",
    ".idea",
    ".vscode",
    "__pycache__",
    "dist",
    "node_modules",
    "target",
}
IGNORED_SUFFIXES = {".log", ".tmp"}
TEXT_SUFFIXES = {
    ".css",
    ".html",
    ".java",
    ".js",
    ".json",
    ".md",
    ".properties",
    ".sql",
    ".ts",
    ".vue",
    ".xml",
    ".yaml",
    ".yml",
}

LAYOUT_TEMPLATES = {
    "sidebar_dense": "Sidebar Dense",
    "top_nav": "Top Navigation",
    "split_workbench": "Split Workbench",
}

LOGIN_TEMPLATES = {
    "clean_card": "Clean Card",
    "split_brand": "Split Brand",
    "admin_terminal": "Admin Terminal",
}


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def _safe_slug(value: str, fallback: str = "customized_project") -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_.-]+", "-", value.strip())
    cleaned = cleaned.strip(".-")[:80]
    return cleaned or fallback


def _project_dir(slug: str) -> Path:
    safe_slug = _safe_slug(slug)
    if safe_slug != slug:
        raise ValueError("invalid project slug")
    project_dir = (GENERATED_DIR / safe_slug).resolve()
    generated_root = GENERATED_DIR.resolve()
    if generated_root not in project_dir.parents:
        raise ValueError("invalid project path")
    if not (project_dir / "manifest.json").exists():
        raise FileNotFoundError(f"project not found: {slug}")
    return project_dir


def _ignore_copy_entries(_: str, names: list[str]) -> set[str]:
    ignored: set[str] = set()
    for name in names:
        if name in IGNORED_DIRS or Path(name).suffix.lower() in IGNORED_SUFFIXES:
            ignored.add(name)
    return ignored


def _hex_to_rgb(color: str) -> tuple[int, int, int]:
    value = color.lstrip("#")
    return int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16)


def _rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    return "#" + "".join(f"{max(0, min(255, part)):02x}" for part in rgb)


def _blend(color: str, other: str, weight: float) -> str:
    first = _hex_to_rgb(color)
    second = _hex_to_rgb(other)
    mixed = tuple(round(first[i] * (1 - weight) + second[i] * weight) for i in range(3))
    return _rgb_to_hex(mixed)


def _theme_palette(theme_color: str) -> dict[str, str]:
    return {
        "primary": theme_color.lower(),
        "primary_dark": _blend(theme_color, "#000000", 0.46),
        "primary_light": _blend(theme_color, "#ffffff", 0.9),
        "primary_border": _blend(theme_color, "#ffffff", 0.75),
    }


def _validate_theme_color(value: str) -> str:
    color = value.strip()
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
        raise ValueError("theme_color must be a hex color like #0f766e")
    return color.lower()


def _replace_text_files(root: Path, replacements: dict[str, str]) -> dict[str, Any]:
    changed_files: list[str] = []
    replacement_count = 0
    for file_path in sorted(root.rglob("*")):
        if file_path.is_dir() or file_path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        if any(part in IGNORED_DIRS for part in file_path.parts):
            continue
        try:
            text = file_path.read_text(encoding="utf-8-sig")
        except UnicodeDecodeError:
            continue
        updated = text
        for old, new in replacements.items():
            if old:
                occurrences = updated.count(old)
                if occurrences:
                    replacement_count += occurrences
                    updated = updated.replace(old, new)
        if updated != text:
            file_path.write_text(updated, encoding="utf-8")
            changed_files.append(str(file_path.relative_to(root)))
    return {"changed_files": changed_files, "replacement_count": replacement_count}


def _apply_theme(frontend_root: Path, theme_color: str) -> dict[str, Any]:
    css_path = frontend_root / "src" / "styles" / "base.css"
    if not css_path.exists():
        return {"changed_files": [], "palette": _theme_palette(theme_color)}

    palette = _theme_palette(theme_color)
    text = css_path.read_text(encoding="utf-8-sig")
    replacements = {
        "#162033": palette["primary_dark"],
        "#2b6f8f": palette["primary"],
        "#0f6b8f": palette["primary"],
        "#eef7fb": palette["primary_light"],
        "#eef9fc": palette["primary_light"],
        "#dbeafe": palette["primary_border"],
        "#f8fbff": palette["primary_light"],
    }
    updated = text
    for old, new in replacements.items():
        updated = updated.replace(old, new)
    if updated != text:
        css_path.write_text(updated, encoding="utf-8")
        changed_files = [str(css_path.relative_to(frontend_root.parent))]
    else:
        changed_files = []
    return {"changed_files": changed_files, "palette": palette}


def _write_customization_files(package_root: Path, info: dict[str, Any]) -> None:
    (package_root / "customization-info.json").write_text(
        json.dumps(info, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    lines = [
        "# Customization Information",
        "",
        f"- Customization ID: {info['customization_id']}",
        f"- Source Project: {info['source_project_slug']}",
        f"- Project Name: {info['project_name']}",
        f"- Theme Color: {info['theme_color']}",
        f"- Created At: {info['created_at']}",
        "",
        "## Changes",
        "",
        "- Replaced visible source project titles with the requested project name.",
        "- Updated the copied `manifest.json` with customization metadata.",
        "- Recolored the copied frontend base stylesheet using the requested theme color.",
    ]
    (package_root / "CUSTOMIZATION_INFO.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def _extract_nav_links(app_vue: str) -> str:
    match = re.search(r"<nav>\s*(.*?)\s*</nav>", app_vue, flags=re.DOTALL)
    if not match:
        return """
        <RouterLink to="/">
          <span>工作台</span>
          <small>dashboard</small>
        </RouterLink>
        """
    return match.group(1).strip()


def _render_app_vue(layout_template: str, project_name: str, nav_links: str) -> str:
    name = html.escape(project_name)
    if layout_template == "top_nav":
        return f"""<template>
  <main class="app-shell layout-topnav">
    <header class="top-nav-shell">
      <div class="brand top-brand">
        <strong>{name}</strong>
        <span>Vue3 Admin Delivery</span>
      </div>
      <nav class="top-nav">
        <RouterLink to="/login">
          <span>登录页</span>
          <small>login</small>
        </RouterLink>
{nav_links}
      </nav>
    </header>
    <section class="workspace">
      <header class="topbar">
        <div>
          <p>Order Console Delivery</p>
          <h1>{name}</h1>
        </div>
        <el-tag type="success" effect="plain">Styled</el-tag>
      </header>
      <RouterView />
    </section>
  </main>
</template>
"""

    if layout_template == "split_workbench":
        return f"""<template>
  <main class="app-shell layout-split">
    <aside class="sidebar split-sidebar">
      <div class="brand">
        <strong>{name}</strong>
        <span>Delivery Workbench</span>
      </div>
      <div class="side-summary">
        <span>Frontend</span>
        <strong>Vue3 + Element Plus</strong>
      </div>
      <nav>
        <RouterLink to="/login">
          <span>登录页</span>
          <small>login</small>
        </RouterLink>
{nav_links}
      </nav>
    </aside>
    <section class="workspace split-workspace">
      <header class="topbar split-topbar">
        <div>
          <p>Customized Project</p>
          <h1>{name}</h1>
        </div>
        <el-tag type="success" effect="plain">Ready</el-tag>
      </header>
      <RouterView />
    </section>
  </main>
</template>
"""

    return f"""<template>
  <main class="app-shell layout-sidebar">
    <aside class="sidebar">
      <div class="brand">
        <strong>{name}</strong>
        <span>Vue3 Admin Scaffold</span>
      </div>
      <nav>
        <RouterLink to="/login">
          <span>登录页</span>
          <small>login</small>
        </RouterLink>
{nav_links}
      </nav>
    </aside>
    <section class="workspace">
      <header class="topbar">
        <div>
          <p>Bishe Factory</p>
          <h1>{name}</h1>
        </div>
        <el-tag type="success" effect="plain">CRUD Ready</el-tag>
      </header>
      <RouterView />
    </section>
  </main>
</template>
"""


def _render_login_vue(login_template: str, project_name: str) -> str:
    name = html.escape(project_name)
    if login_template == "split_brand":
        return f"""<template>
  <main class="login-page split-brand-login">
    <section class="login-brand-panel">
      <p>GRADUATION PROJECT</p>
      <h1>{name}</h1>
      <span>Vue3 + Spring Boot delivery console</span>
    </section>
    <section class="login-card">
      <p>ACCOUNT</p>
      <h2>系统登录</h2>
      <el-form label-position="top">
        <el-form-item label="用户名">
          <el-input placeholder="admin" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input placeholder="password" type="password" show-password />
        </el-form-item>
        <el-button type="primary">进入系统</el-button>
      </el-form>
    </section>
  </main>
</template>
"""

    if login_template == "admin_terminal":
        return f"""<template>
  <main class="login-page terminal-login">
    <section class="terminal-card">
      <p class="terminal-kicker">admin@delivery:~$ login</p>
      <h1>{name}</h1>
      <el-form label-position="top">
        <el-form-item label="operator">
          <el-input placeholder="admin" />
        </el-form-item>
        <el-form-item label="secret">
          <el-input placeholder="password" type="password" show-password />
        </el-form-item>
        <el-button type="primary">AUTHENTICATE</el-button>
      </el-form>
    </section>
  </main>
</template>
"""

    return f"""<template>
  <main class="login-page clean-card-login">
    <section class="login-card">
      <p>WELCOME</p>
      <h1>{name}</h1>
      <el-form label-position="top">
        <el-form-item label="用户名">
          <el-input placeholder="admin" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input placeholder="password" type="password" show-password />
        </el-form-item>
        <el-button type="primary">登录</el-button>
      </el-form>
    </section>
  </main>
</template>
"""


def _ui_style_css(theme_color: str, layout_template: str, login_template: str) -> str:
    palette = _theme_palette(theme_color)
    return f"""

/* ui-style-customization: layout={layout_template}, login={login_template} */
:root {{
  --ui-primary: {palette["primary"]};
  --ui-primary-dark: {palette["primary_dark"]};
  --ui-primary-light: {palette["primary_light"]};
  --ui-primary-border: {palette["primary_border"]};
}}

.layout-sidebar .sidebar,
.layout-split .split-sidebar {{
  background: linear-gradient(180deg, var(--ui-primary-dark), #111827);
}}

.layout-sidebar .sidebar nav a.router-link-active,
.layout-split .sidebar nav a.router-link-active {{
  background: var(--ui-primary);
}}

.layout-topnav {{
  display: block;
  min-height: 100%;
}}

.top-nav-shell {{
  position: sticky;
  top: 0;
  z-index: 10;
  display: grid;
  grid-template-columns: 280px minmax(0, 1fr);
  gap: 18px;
  align-items: center;
  padding: 16px 22px;
  border-bottom: 1px solid #dbe3ea;
  background: rgba(255, 255, 255, 0.96);
  backdrop-filter: blur(12px);
}}

.top-brand {{
  margin: 0;
}}

.top-nav {{
  display: flex;
  gap: 8px;
  overflow-x: auto;
}}

.top-nav a {{
  min-width: 118px;
  border: 1px solid #e2e8f0;
  border-radius: 6px;
  padding: 9px 11px;
  background: #ffffff;
  color: #334155;
}}

.top-nav a.router-link-active {{
  border-color: var(--ui-primary);
  background: var(--ui-primary-light);
  color: var(--ui-primary-dark);
}}

.layout-split {{
  grid-template-columns: 300px minmax(0, 1fr);
  background: linear-gradient(135deg, var(--ui-primary-light), #eef2f7 42%);
}}

.side-summary {{
  display: grid;
  gap: 6px;
  margin: 0 0 20px;
  border: 1px solid rgba(255, 255, 255, 0.18);
  border-radius: 8px;
  padding: 12px;
  background: rgba(255, 255, 255, 0.08);
}}

.side-summary span {{
  color: #a7b4c8;
  font-size: 12px;
}}

.side-summary strong {{
  color: #ffffff;
}}

.split-workspace {{
  padding: 28px;
}}

.split-topbar {{
  border: 1px solid #dbe3ea;
  border-radius: 8px;
  padding: 16px;
  background: rgba(255, 255, 255, 0.86);
}}

.login-page {{
  min-height: calc(100vh - 44px);
  display: grid;
  place-items: center;
  padding: 32px;
}}

.login-card,
.terminal-card,
.login-brand-panel {{
  width: min(440px, 100%);
  border: 1px solid #dbe3ea;
  border-radius: 8px;
  padding: 28px;
  background: #ffffff;
  box-shadow: 0 18px 48px rgba(15, 23, 42, 0.12);
}}

.login-card p,
.login-brand-panel p {{
  margin: 0 0 6px;
  color: var(--ui-primary);
  font-size: 12px;
  font-weight: 800;
}}

.login-card h1,
.login-card h2,
.login-brand-panel h1,
.terminal-card h1 {{
  margin: 0 0 20px;
}}

.login-card .el-button,
.terminal-card .el-button {{
  width: 100%;
}}

.split-brand-login {{
  grid-template-columns: minmax(320px, 0.9fr) minmax(360px, 1fr);
  gap: 0;
  place-items: stretch;
  padding: 0;
}}

.login-brand-panel {{
  display: grid;
  align-content: center;
  width: 100%;
  min-height: 100%;
  border: 0;
  border-radius: 0;
  background: linear-gradient(135deg, var(--ui-primary-dark), var(--ui-primary));
  color: #ffffff;
}}

.login-brand-panel p,
.login-brand-panel span {{
  color: rgba(255, 255, 255, 0.76);
}}

.split-brand-login .login-card {{
  align-self: center;
  justify-self: center;
}}

.terminal-login {{
  background: #0b1220;
}}

.terminal-card {{
  border-color: rgba(34, 197, 94, 0.28);
  background: #101827;
  color: #d1fae5;
  box-shadow: 0 0 0 1px rgba(34, 197, 94, 0.08), 0 24px 80px rgba(0, 0, 0, 0.35);
}}

.terminal-card .terminal-kicker {{
  margin: 0 0 10px;
  color: #34d399;
  font-family: Consolas, monospace;
}}

.terminal-card .el-form-item__label {{
  color: #a7f3d0;
}}

@media (max-width: 900px) {{
  .top-nav-shell,
  .layout-split,
  .split-brand-login {{
    grid-template-columns: 1fr;
  }}

  .top-nav {{
    padding-bottom: 4px;
  }}
}}
"""


def _patch_router_for_login(frontend_root: Path) -> None:
    router_path = frontend_root / "src" / "router" / "index.ts"
    if not router_path.exists():
        return
    text = router_path.read_text(encoding="utf-8-sig")
    if "LoginView" not in text:
        text = text.replace(
            "import DashboardView from '@/views/DashboardView.vue'\n",
            "import DashboardView from '@/views/DashboardView.vue'\nimport LoginView from '@/views/LoginView.vue'\n",
        )
    if "path: '/login'" not in text:
        text = text.replace(
            "  routes: [\n",
            "  routes: [\n    {\n      path: '/login',\n      name: 'login',\n      component: LoginView,\n    },\n",
        )
    router_path.write_text(text, encoding="utf-8")


def _write_ui_style_files(
    output_dir: Path,
    layout_template: str,
    login_template: str,
    project_name: str,
    theme_color: str,
) -> dict[str, Any]:
    frontend_root = output_dir / "frontend"
    app_path = frontend_root / "src" / "App.vue"
    css_path = frontend_root / "src" / "styles" / "base.css"
    login_path = frontend_root / "src" / "views" / "LoginView.vue"

    source_app = app_path.read_text(encoding="utf-8-sig")
    nav_links = _extract_nav_links(source_app)
    app_path.write_text(_render_app_vue(layout_template, project_name, nav_links), encoding="utf-8")
    login_path.write_text(_render_login_vue(login_template, project_name), encoding="utf-8")
    with css_path.open("a", encoding="utf-8") as stream:
        stream.write(_ui_style_css(theme_color, layout_template, login_template))
    _patch_router_for_login(frontend_root)
    return {
        "changed_files": [
            "frontend/src/App.vue",
            "frontend/src/views/LoginView.vue",
            "frontend/src/router/index.ts",
            "frontend/src/styles/base.css",
        ],
        "layout_template": layout_template,
        "login_template": login_template,
    }


def _patch_manifest(package_root: Path, info: dict[str, Any]) -> None:
    manifest_path = package_root / "manifest.json"
    manifest = _read_json(manifest_path)
    manifest["system_name"] = info["project_name"]
    manifest["topic"] = info["project_name"]
    manifest["customized_slug"] = info["output_slug"]
    manifest["customization"] = {
        "customization_id": info["customization_id"],
        "source_project_slug": info["source_project_slug"],
        "project_name": info["project_name"],
        "theme_color": info["theme_color"],
        "created_at": info["created_at"],
    }
    manifest["backend_dir"] = str((package_root / "backend").relative_to(ROOT_DIR))
    manifest["frontend_dir"] = str((package_root / "frontend").relative_to(ROOT_DIR))
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")


def _patch_ui_manifest(package_root: Path, info: dict[str, Any]) -> None:
    manifest_path = package_root / "manifest.json"
    manifest = _read_json(manifest_path)
    manifest["system_name"] = info["project_name"]
    manifest["topic"] = info["project_name"]
    manifest["customized_slug"] = info["output_slug"]
    manifest["ui_style"] = {
        "customization_id": info["customization_id"],
        "source_project_slug": info["source_project_slug"],
        "project_name": info["project_name"],
        "theme_color": info["theme_color"],
        "layout_template": info["layout_template"],
        "login_template": info["login_template"],
        "created_at": info["created_at"],
    }
    manifest["backend_dir"] = str((package_root / "backend").relative_to(ROOT_DIR))
    manifest["frontend_dir"] = str((package_root / "frontend").relative_to(ROOT_DIR))
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")


def _write_ui_style_info(package_root: Path, info: dict[str, Any]) -> None:
    (package_root / "ui-style-info.json").write_text(
        json.dumps(info, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    lines = [
        "# UI Style Customization",
        "",
        f"- Customization ID: {info['customization_id']}",
        f"- Source Project: {info['source_project_slug']}",
        f"- Project Name: {info['project_name']}",
        f"- Theme Color: {info['theme_color']}",
        f"- Layout Template: {info['layout_template']}",
        f"- Login Template: {info['login_template']}",
        f"- Created At: {info['created_at']}",
        "",
        "## Changed Files",
        "",
    ]
    lines.extend(f"- `{rel}`" for rel in info["changed_files"])
    (package_root / "UI_STYLE_INFO.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def customize_basic(payload: dict[str, Any]) -> dict[str, Any]:
    project_slug = str(payload.get("project_slug") or "").strip()
    project_name = str(payload.get("project_name") or "").strip()
    theme_color = _validate_theme_color(str(payload.get("theme_color") or "").strip())

    if not project_slug:
        raise ValueError("project_slug is required")
    if not project_name:
        raise ValueError("project_name is required")

    source_dir = _project_dir(project_slug)
    manifest = _read_json(source_dir / "manifest.json")
    old_names = {
        str(manifest.get("system_name") or ""),
        str(manifest.get("topic") or ""),
    }
    old_names.discard("")

    created_at = datetime.now().astimezone().isoformat(timespec="seconds")
    customization_hash = hashlib.sha1(
        f"{project_slug}|{project_name}|{theme_color}|{created_at}".encode("utf-8")
    ).hexdigest()[:8]
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_slug = _safe_slug(f"{project_slug}_basic_{timestamp}_{customization_hash}")
    output_dir = (CUSTOMIZED_DIR / output_slug).resolve()
    customized_root = CUSTOMIZED_DIR.resolve()
    if customized_root not in output_dir.parents:
        raise ValueError("invalid customization path")

    CUSTOMIZED_DIR.mkdir(parents=True, exist_ok=True)
    if output_dir.exists():
        shutil.rmtree(output_dir)
    shutil.copytree(source_dir, output_dir, ignore=_ignore_copy_entries)

    info = {
        "customization_id": output_slug,
        "source_project_slug": project_slug,
        "source_system_name": manifest.get("system_name") or project_slug,
        "output_slug": output_slug,
        "output_dir": str(output_dir.relative_to(ROOT_DIR)),
        "project_name": project_name,
        "theme_color": theme_color,
        "created_at": created_at,
    }

    replacements = {old_name: project_name for old_name in old_names}
    text_result = _replace_text_files(output_dir, replacements)
    theme_result = _apply_theme(output_dir / "frontend", theme_color)
    _patch_manifest(output_dir, info)
    _write_customization_files(output_dir, info)
    order = create_delivery_order(
        kind="basic_customize",
        title=f"Basic Customize {project_name}",
        source_dir=output_dir,
        package_name=output_slug,
        status="completed",
        project_name=project_name,
        source_project_slug=project_slug,
        metadata={
            "customization_id": output_slug,
            "theme_color": theme_color,
            "text_replacements": text_result["replacement_count"],
        },
    )

    return {
        "status": "completed",
        "customization_id": output_slug,
        "order_id": order["order_id"],
        "source_project_slug": project_slug,
        "output_slug": output_slug,
        "output_dir": str(output_dir.relative_to(ROOT_DIR)),
        "project_name": project_name,
        "theme_color": theme_color,
        "text_replacements": text_result["replacement_count"],
        "changed_files": text_result["changed_files"],
        "theme": theme_result,
        "order_download_url": order["download_url"],
        "order": order,
    }


def customize_ui_style(payload: dict[str, Any]) -> dict[str, Any]:
    project_slug = str(payload.get("project_slug") or "").strip()
    requested_name = str(payload.get("project_name") or "").strip()
    theme_color = _validate_theme_color(str(payload.get("theme_color") or "#2563eb").strip())
    layout_template = str(payload.get("layout_template") or "sidebar_dense").strip()
    login_template = str(payload.get("login_template") or "clean_card").strip()

    if not project_slug:
        raise ValueError("project_slug is required")
    if layout_template not in LAYOUT_TEMPLATES:
        raise ValueError(f"unknown layout_template: {layout_template}")
    if login_template not in LOGIN_TEMPLATES:
        raise ValueError(f"unknown login_template: {login_template}")

    source_dir = _project_dir(project_slug)
    manifest = _read_json(source_dir / "manifest.json")
    project_name = requested_name or str(manifest.get("system_name") or project_slug)
    old_names = {
        str(manifest.get("system_name") or ""),
        str(manifest.get("topic") or ""),
    }
    old_names.discard("")

    created_at = datetime.now().astimezone().isoformat(timespec="seconds")
    customization_hash = hashlib.sha1(
        f"{project_slug}|{project_name}|{theme_color}|{layout_template}|{login_template}|{created_at}".encode("utf-8")
    ).hexdigest()[:8]
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_slug = _safe_slug(f"{project_slug}_ui_{timestamp}_{customization_hash}")
    output_dir = (CUSTOMIZED_DIR / output_slug).resolve()
    customized_root = CUSTOMIZED_DIR.resolve()
    if customized_root not in output_dir.parents:
        raise ValueError("invalid customization path")

    CUSTOMIZED_DIR.mkdir(parents=True, exist_ok=True)
    if output_dir.exists():
        shutil.rmtree(output_dir)
    shutil.copytree(source_dir, output_dir, ignore=_ignore_copy_entries)

    text_result = _replace_text_files(output_dir, {old_name: project_name for old_name in old_names})
    theme_result = _apply_theme(output_dir / "frontend", theme_color)
    ui_result = _write_ui_style_files(
        output_dir,
        layout_template=layout_template,
        login_template=login_template,
        project_name=project_name,
        theme_color=theme_color,
    )

    info = {
        "customization_id": output_slug,
        "source_project_slug": project_slug,
        "source_system_name": manifest.get("system_name") or project_slug,
        "output_slug": output_slug,
        "output_dir": str(output_dir.relative_to(ROOT_DIR)),
        "project_name": project_name,
        "theme_color": theme_color,
        "layout_template": layout_template,
        "login_template": login_template,
        "layout_template_name": LAYOUT_TEMPLATES[layout_template],
        "login_template_name": LOGIN_TEMPLATES[login_template],
        "created_at": created_at,
        "changed_files": sorted(set(text_result["changed_files"] + theme_result["changed_files"] + ui_result["changed_files"])),
        "text_replacements": text_result["replacement_count"],
    }
    _patch_ui_manifest(output_dir, info)
    _write_ui_style_info(output_dir, info)
    order = create_delivery_order(
        kind="ui_style_customize",
        title=f"UI Style Customize {project_name}",
        source_dir=output_dir,
        package_name=output_slug,
        status="completed",
        project_name=project_name,
        source_project_slug=project_slug,
        metadata={
            "customization_id": output_slug,
            "theme_color": theme_color,
            "layout_template": layout_template,
            "login_template": login_template,
            "text_replacements": info["text_replacements"],
        },
    )

    return {
        "status": "completed",
        "customization_id": output_slug,
        "order_id": order["order_id"],
        "source_project_slug": project_slug,
        "output_slug": output_slug,
        "output_dir": str(output_dir.relative_to(ROOT_DIR)),
        "project_name": project_name,
        "theme_color": theme_color,
        "layout_template": layout_template,
        "login_template": login_template,
        "changed_files": info["changed_files"],
        "text_replacements": info["text_replacements"],
        "order_download_url": order["download_url"],
        "order": order,
    }
