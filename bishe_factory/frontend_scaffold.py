from __future__ import annotations

import json
import shutil
import time
from pathlib import Path
from typing import Any

from .backend_scaffold import GENERATED_DIR, slugify_system_name, write_text
from .engine import OUTPUT_DIR, safe_dir_name


def load_schema(topic: str) -> dict[str, Any]:
    schema_path = OUTPUT_DIR / safe_dir_name(topic) / "schema.json"
    if not schema_path.exists():
        raise FileNotFoundError(f"缺少 schema.json: {schema_path}")
    return json.loads(schema_path.read_text(encoding="utf-8-sig"))


def render_package_json(slug: str) -> str:
    return json.dumps(
        {
            "name": f"{slug}-frontend",
            "version": "0.1.0",
            "private": True,
            "type": "module",
            "scripts": {
                "dev": "vite --host 127.0.0.1",
                "build": "vue-tsc --noEmit && vite build",
                "preview": "vite preview",
            },
            "dependencies": {
                "@vitejs/plugin-vue": "^5.0.4",
                "axios": "^1.6.8",
                "element-plus": "^2.7.2",
                "vue": "^3.4.21",
                "vue-router": "^4.3.0",
            },
            "devDependencies": {
                "typescript": "^5.4.5",
                "vite": "^5.2.8",
                "vue-tsc": "^2.0.11",
            },
        },
        ensure_ascii=False,
        indent=2,
    )


def render_index_html(system_name: str) -> str:
    return f"""<!doctype html>
<html lang="zh-CN">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{system_name}</title>
  </head>
  <body>
    <div id="app"></div>
    <script type="module" src="/src/main.ts"></script>
  </body>
</html>
"""


def render_vite_config() -> str:
    return """import { fileURLToPath, URL } from 'node:url'
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url)),
    },
  },
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8080',
        changeOrigin: true,
      },
    },
  },
})
"""


def render_tsconfig() -> str:
    return """{
  "compilerOptions": {
    "target": "ES2020",
    "useDefineForClassFields": true,
    "module": "ESNext",
    "moduleResolution": "Node",
    "strict": true,
    "jsx": "preserve",
    "resolveJsonModule": true,
    "isolatedModules": true,
    "esModuleInterop": true,
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "skipLibCheck": true,
    "baseUrl": ".",
    "paths": {
      "@/*": ["src/*"]
    }
  },
  "include": ["src/**/*.ts", "src/**/*.vue"],
  "references": []
}
"""


def render_main_ts() -> str:
    return """import { createApp } from 'vue'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import App from './App.vue'
import router from './router'
import './styles/base.css'

createApp(App).use(router).use(ElementPlus).mount('#app')
"""


def render_app_vue(system_name: str, tables: list[dict[str, Any]]) -> str:
    table_items = "\n".join(
        f"        <li>{table.get('comment') or table['table_name']}<span>{table['table_name']}</span></li>"
        for table in tables[:8]
    )
    return f"""<template>
  <main class="app-shell">
    <aside class="sidebar">
      <div class="brand">
        <strong>{system_name}</strong>
        <span>Bishe Factory</span>
      </div>
      <nav>
        <RouterLink to="/">工作台</RouterLink>
      </nav>
    </aside>
    <section class="workspace">
      <header class="topbar">
        <h1>{system_name}</h1>
        <el-tag type="success" effect="plain">Vue3 Skeleton</el-tag>
      </header>
      <RouterView />
      <section class="schema-preview">
        <h2>数据模块</h2>
        <ul>
{table_items}
        </ul>
      </section>
    </section>
  </main>
</template>
"""


def render_router() -> str:
    return """import { createRouter, createWebHistory } from 'vue-router'
import DashboardView from '@/views/DashboardView.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'dashboard',
      component: DashboardView,
    },
  ],
})

export default router
"""


def render_request_ts() -> str:
    return """import axios from 'axios'

export const request = axios.create({
  baseURL: '/api',
  timeout: 10000,
})

request.interceptors.response.use(
  response => response.data,
  error => Promise.reject(error),
)
"""


def render_dashboard(system_name: str, table_count: int) -> str:
    return f"""<template>
  <section class="dashboard">
    <el-row :gutter="16">
      <el-col :span="8">
        <el-statistic title="系统模块" :value="{table_count}" />
      </el-col>
      <el-col :span="8">
        <el-statistic title="后端接口前缀" value="/api" />
      </el-col>
      <el-col :span="8">
        <el-statistic title="工程状态" value="Skeleton" />
      </el-col>
    </el-row>
    <el-empty description="{system_name} 前端 CRUD 页面待生成" />
  </section>
</template>
"""


def render_base_css() -> str:
    return """html,
body,
#app {
  height: 100%;
  margin: 0;
}

body {
  color: #202124;
  background: #f6f7f9;
  font-family: "Microsoft YaHei", "Segoe UI", sans-serif;
}

a {
  color: inherit;
  text-decoration: none;
}

.app-shell {
  display: grid;
  grid-template-columns: 248px minmax(0, 1fr);
  min-height: 100%;
}

.sidebar {
  background: #111827;
  color: #f9fafb;
  padding: 24px 18px;
}

.brand {
  display: grid;
  gap: 6px;
  margin-bottom: 32px;
}

.brand strong {
  font-size: 18px;
  line-height: 1.4;
}

.brand span {
  color: #9ca3af;
  font-size: 12px;
}

.sidebar nav a {
  display: block;
  border-radius: 6px;
  padding: 10px 12px;
  background: rgba(255, 255, 255, 0.08);
}

.workspace {
  padding: 24px;
}

.topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 20px;
}

.topbar h1 {
  margin: 0;
  font-size: 22px;
  line-height: 1.4;
}

.dashboard,
.schema-preview {
  background: #ffffff;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 18px;
  margin-bottom: 16px;
}

.schema-preview h2 {
  margin: 0 0 12px;
  font-size: 16px;
}

.schema-preview ul {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 10px;
  padding: 0;
  margin: 0;
  list-style: none;
}

.schema-preview li {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  border: 1px solid #edf0f3;
  border-radius: 6px;
  padding: 10px 12px;
  background: #fafafa;
}

.schema-preview li span {
  color: #6b7280;
  font-size: 12px;
}
"""


def render_module_api(table: dict[str, Any]) -> str:
    name = table["table_name"].replace("_", "-")
    const_name = "".join(part.capitalize() for part in table["table_name"].split("_") if part)
    const_name = const_name[:1].lower() + const_name[1:]
    return f"""import {{ request }} from '@/api/request'

const baseUrl = '/{name}'

export const {const_name}Api = {{
  page(params?: Record<string, unknown>) {{
    return request.get(baseUrl, {{ params }})
  }},
  detail(id: number | string) {{
    return request.get(`${{baseUrl}}/${{id}}`)
  }},
  create(data: Record<string, unknown>) {{
    return request.post(baseUrl, data)
  }},
  update(id: number | string, data: Record<string, unknown>) {{
    return request.put(`${{baseUrl}}/${{id}}`, data)
  }},
  remove(id: number | string) {{
    return request.delete(`${{baseUrl}}/${{id}}`)
  }},
}}
"""


def scaffold_frontend(topic: str) -> dict[str, Any]:
    schema = load_schema(topic)
    slug = slugify_system_name(str(schema["system_name"]))
    project_dir = GENERATED_DIR / slug
    frontend_dir = project_dir / "frontend"
    if frontend_dir.exists():
        shutil.rmtree(frontend_dir)
    frontend_dir.mkdir(parents=True, exist_ok=True)

    tables = list(schema.get("tables", []))
    write_text(frontend_dir / "package.json", render_package_json(slug))
    write_text(frontend_dir / "index.html", render_index_html(str(schema["system_name"])))
    write_text(frontend_dir / "vite.config.ts", render_vite_config())
    write_text(frontend_dir / "tsconfig.json", render_tsconfig())
    write_text(frontend_dir / "src" / "main.ts", render_main_ts())
    write_text(frontend_dir / "src" / "App.vue", render_app_vue(str(schema["system_name"]), tables))
    write_text(frontend_dir / "src" / "router" / "index.ts", render_router())
    write_text(frontend_dir / "src" / "api" / "request.ts", render_request_ts())
    write_text(frontend_dir / "src" / "views" / "DashboardView.vue", render_dashboard(str(schema["system_name"]), len(tables)))
    write_text(frontend_dir / "src" / "styles" / "base.css", render_base_css())
    write_text(frontend_dir / "src" / "layouts" / ".gitkeep", "")

    for table in tables:
        write_text(frontend_dir / "src" / "api" / "modules" / f"{table['table_name']}.ts", render_module_api(table))

    manifest_path = project_dir / "manifest.json"
    manifest: dict[str, Any] = {}
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    manifest.update(
        {
            "topic": topic,
            "system_name": schema["system_name"],
            "slug": slug,
            "frontend_dir": str(frontend_dir.relative_to(GENERATED_DIR.parent)),
            "frontend_stack": ["Vue 3", "Vite", "TypeScript", "Element Plus", "Axios", "Vue Router"],
            "frontend_generated_at": int(time.time() * 1000),
        }
    )
    write_text(manifest_path, json.dumps(manifest, ensure_ascii=False, indent=2))
    return manifest
