from __future__ import annotations

import json
import shutil
import time
from pathlib import Path
from typing import Any

from .backend_scaffold import (
    GENERATED_DIR,
    slugify_system_name,
    snake_to_camel,
    snake_to_kebab,
    snake_to_pascal,
    write_text,
)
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
        target: process.env.VITE_API_TARGET || 'http://127.0.0.1:8080',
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


def display_name(table: dict[str, Any]) -> str:
    comment = str(table.get("comment") or table["table_name"])
    return comment.split("，", 1)[0].replace("表", "") or table["table_name"]


def is_audit_field(field: dict[str, Any]) -> bool:
    return field["name"] in {"create_time", "update_time", "is_deleted"}


def form_fields(table: dict[str, Any]) -> list[dict[str, Any]]:
    fields: list[dict[str, Any]] = []
    for field in table.get("fields", []):
        if field.get("is_primary") or field.get("auto_increment") or is_audit_field(field):
            continue
        fields.append(field)
    return fields


def table_fields(table: dict[str, Any]) -> list[dict[str, Any]]:
    fields: list[dict[str, Any]] = []
    for field in table.get("fields", []):
        if field["name"] == "is_deleted":
            continue
        fields.append(field)
        if len(fields) >= 8:
            break
    return fields


def field_label(field: dict[str, Any]) -> str:
    comment = str(field.get("comment") or field["name"])
    return comment.split("，", 1)[0].split("：", 1)[0][:16] or field["name"]


def reference_for_field(table: dict[str, Any], field: dict[str, Any]) -> dict[str, Any] | None:
    for item in table.get("foreign_keys", []):
        if item.get("field") == field.get("name"):
            return item
    return None


def display_prop_for_table(table_name: str) -> str:
    preferred = {
        "sys_user": "realName",
        "student_class": "className",
        "subject": "subjectName",
        "question": "title",
        "exam_paper": "paperName",
        "exam": "examName",
        "exam_record": "id",
    }
    return preferred.get(table_name, "id")


def display_prefix_for_table(table_name: str) -> str:
    preferred = {
        "sys_user": "用户",
        "student_class": "班级",
        "subject": "科目",
        "question": "题目",
        "exam_paper": "试卷",
        "exam": "考试",
        "exam_record": "考试记录",
    }
    return preferred.get(table_name, "记录")


def ref_options_name(ref_table: str) -> str:
    return f"{snake_to_camel(ref_table)}Options"


def input_type(field: dict[str, Any], table: dict[str, Any] | None = None) -> str:
    if table and reference_for_field(table, field):
        return "reference"
    if enum_options(field):
        return "enum"
    name = str(field["name"]).lower()
    java_type = str(field.get("java_type") or "")
    mysql_type = str(field.get("type") or "").lower()
    comment = str(field.get("comment") or "")
    if java_type in {"Integer", "Long", "BigDecimal"}:
        return "number"
    if java_type == "LocalDateTime":
        return "datetime"
    if java_type == "LocalDate":
        return "date"
    if "text" in mysql_type or any(key in comment for key in ["内容", "备注", "描述", "说明"]):
        return "textarea"
    if "password" in name:
        return "password"
    return "text"


def enum_options(field: dict[str, Any]) -> list[tuple[int, str, str]]:
    name = str(field["name"]).lower()
    comment = str(field.get("comment") or "")
    if name == "gender":
        return [(0, "未知", "info"), (1, "男", "primary"), (2, "女", "danger")]
    if name in {"role_type", "role"}:
        return [(1, "管理员", "danger"), (2, "教师", "warning"), (3, "学生", "success")]
    if name == "question_type":
        return [(1, "单选题", "primary"), (2, "多选题", "warning"), (3, "判断题", "success"), (4, "填空题", "info"), (5, "简答题", "danger")]
    if name == "difficulty":
        return [(1, "简单", "success"), (2, "中等", "warning"), (3, "困难", "danger")]
    if name == "paper_type":
        return [(1, "固定试卷", "primary"), (2, "随机试卷", "warning")]
    if name == "assign_type":
        return [(1, "按班级", "primary"), (2, "按学生", "success")]
    if name == "record_status":
        return [(0, "考试中", "warning"), (1, "待批阅", "primary"), (2, "已批阅", "success"), (3, "已作废", "info")]
    if name == "judge_status":
        return [(0, "未判题", "warning"), (1, "系统判题", "success"), (2, "教师批阅", "primary")]
    if name == "is_correct":
        return [(0, "错误", "danger"), (1, "正确", "success")]
    if name == "is_passed":
        return [(0, "未通过", "danger"), (1, "通过", "success")]
    if name == "status":
        if "考试参与" in comment:
            return [(0, "未开始", "info"), (1, "考试中", "warning"), (2, "已交卷", "success"), (3, "缺考", "danger")]
        if "考试状态" in comment:
            return [(0, "未发布", "info"), (1, "已发布", "success"), (2, "已结束", "primary")]
        return [(0, "停用", "info"), (1, "启用", "success")]
    return []


def render_enum_options(field: dict[str, Any]) -> str:
    return "\n".join(
        f"  {value}: {{ label: {js_string(label)}, type: {js_string(tag_type)} }},"
        for value, label, tag_type in enum_options(field)
    )


def enum_const_name(field: dict[str, Any]) -> str:
    return f"{snake_to_camel(field['name'])}Options"


def enum_field_constants(fields: list[dict[str, Any]]) -> str:
    blocks = []
    seen: set[str] = set()
    for field in fields:
        options = enum_options(field)
        const_name = enum_const_name(field)
        if not options or const_name in seen:
            continue
        seen.add(const_name)
        blocks.append(
            f"""const {const_name}: Record<number, {{ label: string; type: 'success' | 'warning' | 'danger' | 'info' | 'primary' }}> = {{
{render_enum_options(field)}
}}"""
        )
    return "\n\n".join(blocks)


def references_for_table(table: dict[str, Any]) -> list[dict[str, Any]]:
    refs: list[dict[str, Any]] = []
    seen: set[str] = set()
    for field in table.get("fields", []):
        reference = reference_for_field(table, field)
        if not reference:
            continue
        ref_table = str(reference["ref_table"])
        if ref_table in seen:
            continue
        seen.add(ref_table)
        refs.append(reference)
    return refs


def render_reference_imports(table: dict[str, Any]) -> str:
    lines = []
    current_api = f"{snake_to_camel(table['table_name'])}Api"
    for reference in references_for_table(table):
        ref_table = str(reference["ref_table"])
        api_name = f"{snake_to_camel(ref_table)}Api"
        if api_name == current_api:
            continue
        lines.append(f"import {{ {api_name} }} from '@/api/modules/{ref_table}'")
    return "\n".join(lines)


def render_reference_states(table: dict[str, Any]) -> str:
    lines = []
    for reference in references_for_table(table):
        ref_table = str(reference["ref_table"])
        lines.append(f"const {ref_options_name(ref_table)} = ref<Array<{{ id: number | string; label: string }}>>([])")
    return "\n".join(lines)


def render_reference_loaders(table: dict[str, Any]) -> str:
    blocks = []
    current_api = f"{snake_to_camel(table['table_name'])}Api"
    for reference in references_for_table(table):
        ref_table = str(reference["ref_table"])
        api_name = f"{snake_to_camel(ref_table)}Api"
        options_name = ref_options_name(ref_table)
        display_prop = display_prop_for_table(ref_table)
        prefix = display_prefix_for_table(ref_table)
        source = "page" if api_name != current_api else "selfPage"
        if source == "selfPage":
            request_line = f"const response = await {api_name}.page({{ current: 1, size: 100 }}) as any"
        else:
            request_line = f"const response = await {api_name}.page({{ current: 1, size: 100 }}) as any"
        blocks.append(
            f"""async function load{snake_to_pascal(ref_table)}Options() {{
  {request_line}
  const page = pagePayload(response)
  {options_name}.value = (page.records ?? []).map((item: Row) => ({{
    id: item.id,
    label: item.{display_prop} ? `${{item.{display_prop}}}` : `{prefix}#${{item.id}}`,
  }}))
}}"""
        )
    return "\n\n".join(blocks)


def render_reference_load_calls(table: dict[str, Any]) -> str:
    refs = references_for_table(table)
    if not refs:
        return ""
    calls = ", ".join(f"load{snake_to_pascal(str(reference['ref_table']))}Options()" for reference in refs)
    return f"  await Promise.all([{calls}])"


def render_table_column(table: dict[str, Any], field: dict[str, Any]) -> str:
    prop = snake_to_camel(field["name"])
    label = field_label(field)
    reference = reference_for_field(table, field)
    if reference:
        options_name = ref_options_name(str(reference["ref_table"]))
        return f"""      <el-table-column label="{label}" min-width="180">
        <template #default="{{ row }}">
          <span class="ref-text">{{{{ optionLabel({options_name}, row.{prop}) }}}}</span>
        </template>
      </el-table-column>"""
    options = enum_options(field)
    if options:
        const_name = enum_const_name(field)
        return f"""      <el-table-column label="{label}" min-width="140">
        <template #default="{{ row }}">
          <el-tag :type="{const_name}[row.{prop}]?.type || 'info'" effect="plain">
            {{{{ {const_name}[row.{prop}]?.label ?? row.{prop} ?? '-' }}}}
          </el-tag>
        </template>
      </el-table-column>"""
    return f"""      <el-table-column
        prop="{prop}"
        label="{label}"
        min-width="150"
        show-overflow-tooltip
      />"""


def render_app_vue(system_name: str, tables: list[dict[str, Any]]) -> str:
    menu_items = "\n".join(
        f"""        <RouterLink to="/{snake_to_kebab(table['table_name'])}">
          <span>{display_name(table)}</span>
          <small>{table['table_name']}</small>
        </RouterLink>"""
        for table in tables
    )
    return f"""<template>
  <main class="app-shell">
    <aside class="sidebar">
      <div class="brand">
        <strong>{system_name}</strong>
        <span>Vue3 Admin Scaffold</span>
      </div>
      <nav>
        <RouterLink to="/">
          <span>工作台</span>
          <small>dashboard</small>
        </RouterLink>
{menu_items}
      </nav>
    </aside>
    <section class="workspace">
      <header class="topbar">
        <div>
          <p>Bishe Factory</p>
          <h1>{system_name}</h1>
        </div>
        <el-tag type="success" effect="plain">CRUD Ready</el-tag>
      </header>
      <RouterView />
    </section>
  </main>
</template>
"""


def render_router(tables: list[dict[str, Any]]) -> str:
    imports = "\n".join(
        f"import {snake_to_pascal(table['table_name'])}View from '@/views/{snake_to_pascal(table['table_name'])}View.vue'"
        for table in tables
    )
    routes = "\n".join(
        f"""    {{
      path: '/{snake_to_kebab(table['table_name'])}',
      name: '{snake_to_camel(table['table_name'])}',
      component: {snake_to_pascal(table['table_name'])}View,
    }},"""
        for table in tables
    )
    return f"""import {{ createRouter, createWebHistory }} from 'vue-router'
import DashboardView from '@/views/DashboardView.vue'
{imports}

const router = createRouter({{
  history: createWebHistory(),
  routes: [
    {{
      path: '/',
      name: 'dashboard',
      component: DashboardView,
    }},
{routes}
  ],
}})

export default router
"""


def render_request_ts() -> str:
    return """import axios from 'axios'
import { ElMessage } from 'element-plus'

export const request = axios.create({
  baseURL: '/api',
  timeout: 10000,
})

request.interceptors.response.use(
  response => response.data,
  error => {
    const message =
      error?.response?.data?.message ||
      error?.response?.data?.error ||
      error?.message ||
      'Request failed; check required fields or backend service.'
    ElMessage.error(message)
    return Promise.reject(error)
  },
)
"""


def render_dashboard(system_name: str, tables: list[dict[str, Any]]) -> str:
    table_count = len(tables)
    field_count = sum(len(table.get("fields", [])) for table in tables)
    module_cards = "\n".join(
        f"""      <article>
        <strong>{display_name(table)}</strong>
        <span>{table['table_name']}</span>
        <RouterLink to="/{snake_to_kebab(table['table_name'])}">进入管理</RouterLink>
      </article>"""
        for table in tables
    )
    return f"""<template>
  <section class="dashboard">
    <div class="hero-panel">
      <div>
        <p>Generated Admin</p>
        <h2>{system_name}</h2>
      </div>
      <el-tag size="large" type="success" effect="dark">Spring Boot API /api</el-tag>
    </div>
    <el-row :gutter="16" class="metric-row">
      <el-col :xs="24" :sm="8">
        <el-statistic title="数据模块" :value="{table_count}" />
      </el-col>
      <el-col :xs="24" :sm="8">
        <el-statistic title="字段总数" :value="{field_count}" />
      </el-col>
      <el-col :xs="24" :sm="8">
        <el-statistic title="CRUD 页面" :value="{table_count}" />
      </el-col>
    </el-row>
    <section class="module-grid">
{module_cards}
    </section>
  </section>
</template>
"""


def js_string(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def form_default(field: dict[str, Any], table: dict[str, Any] | None = None) -> str:
    kind = input_type(field, table)
    if kind in {"number", "reference"}:
        return "undefined"
    if kind in {"date", "datetime"}:
        return "null"
    return "''"


def render_form_control(table: dict[str, Any], field: dict[str, Any]) -> str:
    prop = snake_to_camel(field["name"])
    kind = input_type(field, table)
    placeholder = field_label(field)
    reference = reference_for_field(table, field)
    if kind == "reference" and reference:
        options_name = ref_options_name(str(reference["ref_table"]))
        return f"""          <el-select
            v-model="formModel.{prop}"
            filterable
            clearable
            placeholder="请选择{placeholder}"
            class="form-control"
          >
            <el-option
              v-for="item in {options_name}"
              :key="item.id"
              :label="item.label"
              :value="item.id"
            />
          </el-select>"""
    if kind == "enum":
        options = "\n".join(
            f"""              <el-option label="{label}" :value="{value}" />"""
            for value, label, _tag_type in enum_options(field)
        )
        return f"""          <el-select v-model="formModel.{prop}" placeholder="请选择{placeholder}" class="form-control">
{options}
          </el-select>"""
    if kind == "number":
        return f"""          <el-input-number
            v-model="formModel.{prop}"
            :min="0"
            controls-position="right"
            class="form-control"
          />"""
    if kind == "datetime":
        return f"""          <el-date-picker
            v-model="formModel.{prop}"
            type="datetime"
            value-format="YYYY-MM-DDTHH:mm:ss"
            placeholder="选择{placeholder}"
            class="form-control"
          />"""
    if kind == "date":
        return f"""          <el-date-picker
            v-model="formModel.{prop}"
            type="date"
            value-format="YYYY-MM-DD"
            placeholder="选择{placeholder}"
            class="form-control"
          />"""
    if kind == "textarea":
        return f"""          <el-input
            v-model="formModel.{prop}"
            type="textarea"
            :rows="3"
            placeholder="请输入{placeholder}"
          />"""
    if kind == "password":
        return f"""          <el-input
            v-model="formModel.{prop}"
            type="password"
            show-password
            placeholder="请输入{placeholder}"
          />"""
    return f"""          <el-input v-model="formModel.{prop}" placeholder="请输入{placeholder}" />"""


def render_crud_view(table: dict[str, Any]) -> str:
    table_name = table["table_name"]
    title = display_name(table)
    api_name = f"{snake_to_camel(table_name)}Api"
    route = snake_to_kebab(table_name)
    columns = "\n".join(
        render_table_column(table, field)
        for field in table_fields(table)
    )
    editable_fields = form_fields(table)
    enum_constants = enum_field_constants(table_fields(table) + editable_fields)
    reference_imports = render_reference_imports(table)
    reference_states = render_reference_states(table)
    reference_loaders = render_reference_loaders(table)
    reference_load_calls = render_reference_load_calls(table)
    form_items = "\n".join(
        f"""        <el-form-item label="{field_label(field)}">
{render_form_control(table, field)}
        </el-form-item>"""
        for field in editable_fields
    )
    form_state = "\n".join(
        f"  {snake_to_camel(field['name'])}: {form_default(field, table)},"
        for field in editable_fields
    )
    reset_lines = "\n".join(
        f"  formModel.{snake_to_camel(field['name'])} = {form_default(field, table)}"
        for field in editable_fields
    )
    edit_lines = "\n".join(
        f"  formModel.{snake_to_camel(field['name'])} = row.{snake_to_camel(field['name'])} ?? {form_default(field, table)}"
        for field in editable_fields
    )
    return f"""<template>
  <section class="crud-page">
    <div class="page-heading">
      <div>
        <p>{table_name}</p>
        <h2>{title}</h2>
      </div>
      <el-button type="primary" @click="openCreate">新增</el-button>
    </div>

    <div class="toolbar">
      <el-input
        v-model="keyword"
        clearable
        placeholder="输入关键词后刷新列表"
        @keyup.enter="fetchPage"
      />
      <el-button type="primary" plain @click="fetchPage">查询</el-button>
      <el-button @click="resetSearch">重置</el-button>
      <span>当前 {{{{ tableSummary }}}}</span>
    </div>

    <el-table
      v-loading="loading"
      :data="rows"
      border
      stripe
      class="data-table"
      empty-text="暂无数据，请先新增记录或接入测试数据"
    >
{columns}
      <el-table-column label="操作" fixed="right" width="150">
        <template #default="{{ row }}">
          <el-button link type="primary" @click="openEdit(row)">编辑</el-button>
          <el-button link type="danger" @click="removeRow(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <div class="pager">
      <el-pagination
        v-model:current-page="pager.current"
        v-model:page-size="pager.size"
        background
        layout="total, sizes, prev, pager, next"
        :page-sizes="[10, 20, 50]"
        :total="pager.total"
        @size-change="handleSizeChange"
        @current-change="fetchPage"
      />
    </div>

    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="640px">
      <el-form label-width="132px" class="edit-form">
{form_items}
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="submitForm">保存</el-button>
      </template>
    </el-dialog>
  </section>
</template>

<script setup lang="ts">
import {{ computed, onMounted, reactive, ref }} from 'vue'
import {{ ElMessage, ElMessageBox }} from 'element-plus'
import {{ {api_name} }} from '@/api/modules/{table_name}'
{reference_imports}

type Row = Record<string, any>

{enum_constants}
{reference_states}

const rows = ref<Row[]>([])
const loading = ref(false)
const saving = ref(false)
const dialogVisible = ref(false)
const keyword = ref('')
const editingId = ref<number | string>()
const pager = reactive({{
  current: 1,
  size: 10,
  total: 0,
}})
const formModel = reactive<Row>({{
{form_state}
}})

const dialogTitle = computed(() => (editingId.value ? '编辑{title}' : '新增{title}'))
const tableSummary = computed(() => `${{rows.value.length}} / ${{pager.total}}`)

function pagePayload(response: any) {{
  return response?.data ?? response ?? {{}}
}}

function optionLabel(options: Array<{{ id: number | string; label: string }}>, value: number | string | undefined) {{
  if (value === undefined || value === null) {{
    return '-'
  }}
  return options.find(item => `${{item.id}}` === `${{value}}`)?.label ?? `#${{value}}`
}}

{reference_loaders}

function resetForm() {{
  editingId.value = undefined
{reset_lines}
}}

async function fetchPage() {{
  loading.value = true
  try {{
    const response = await {api_name}.page({{
      current: pager.current,
      size: pager.size,
      keyword: keyword.value || undefined,
    }}) as any
    const page = pagePayload(response)
    rows.value = page.records ?? []
    pager.total = Number(page.total ?? rows.value.length)
  }} finally {{
    loading.value = false
  }}
}}

function resetSearch() {{
  keyword.value = ''
  pager.current = 1
  fetchPage()
}}

function openCreate() {{
  resetForm()
  dialogVisible.value = true
}}

function openEdit(row: Row) {{
  resetForm()
  editingId.value = row.id
{edit_lines}
  dialogVisible.value = true
}}

async function submitForm() {{
  saving.value = true
  try {{
    if (editingId.value) {{
      await {api_name}.update(editingId.value, formModel)
    }} else {{
      await {api_name}.create(formModel)
    }}
    ElMessage.success('保存成功')
    dialogVisible.value = false
    await fetchPage()
  }} finally {{
    saving.value = false
  }}
}}

async function removeRow(row: Row) {{
  await ElMessageBox.confirm('确认删除这条记录吗？', '删除确认', {{ type: 'warning' }})
  await {api_name}.remove(row.id)
  ElMessage.success('删除成功')
  await fetchPage()
}}

function handleSizeChange(size: number) {{
  pager.size = size
  pager.current = 1
  fetchPage()
}}

onMounted(async () => {{
{reference_load_calls}
  await fetchPage()
}})
</script>
"""


def render_base_css() -> str:
    return """html,
body,
#app {
  height: 100%;
  margin: 0;
}

body {
  color: #1f2937;
  background: #eef2f7;
  font-family: "Microsoft YaHei", "Segoe UI", sans-serif;
}

a {
  color: inherit;
  text-decoration: none;
}

.app-shell {
  display: grid;
  grid-template-columns: 260px minmax(0, 1fr);
  min-height: 100%;
}

.sidebar {
  position: sticky;
  top: 0;
  height: 100vh;
  overflow: auto;
  background: #162033;
  color: #f9fafb;
  padding: 22px 16px;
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
  color: #a7b4c8;
  font-size: 12px;
}

.sidebar nav a {
  display: grid;
  gap: 2px;
  border-radius: 6px;
  padding: 9px 11px;
  margin-bottom: 4px;
  color: #dbe5f4;
}

.sidebar nav a.router-link-active {
  color: #ffffff;
  background: #2b6f8f;
}

.sidebar nav span {
  font-size: 14px;
}

.sidebar nav small {
  color: #94a3b8;
  font-size: 11px;
}

.workspace {
  min-width: 0;
  padding: 22px;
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

.topbar p,
.hero-panel p,
.page-heading p {
  margin: 0 0 4px;
  color: #64748b;
  font-size: 12px;
  text-transform: uppercase;
}

.dashboard,
.crud-page,
.hero-panel {
  background: #ffffff;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 18px;
  margin-bottom: 16px;
}

.hero-panel,
.page-heading,
.toolbar,
.pager {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
}

.hero-panel h2,
.page-heading h2 {
  margin: 0;
  font-size: 20px;
}

.metric-row {
  margin-bottom: 16px;
}

.module-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
  gap: 12px;
}

.module-grid article {
  display: grid;
  gap: 8px;
  border: 1px solid #e2e8f0;
  border-radius: 6px;
  padding: 14px;
  background: #f8fafc;
}

.module-grid span {
  color: #64748b;
  font-size: 12px;
}

.module-grid a {
  color: #0f6b8f;
  font-weight: 600;
}

.crud-page {
  overflow: hidden;
}

.toolbar {
  margin: 16px 0;
}

.toolbar .el-input {
  max-width: 320px;
}

.toolbar span {
  margin-left: auto;
  color: #64748b;
  font-size: 13px;
}

.data-table {
  width: 100%;
}

.pager {
  justify-content: flex-end;
  margin-top: 16px;
}

.edit-form {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  column-gap: 14px;
}

.edit-form .el-form-item {
  margin-bottom: 16px;
}

.form-control {
  width: 100%;
}

@media (max-width: 900px) {
  .app-shell {
    grid-template-columns: 1fr;
  }

  .sidebar {
    position: static;
    height: auto;
  }

  .edit-form {
    grid-template-columns: 1fr;
  }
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
    slug = slugify_system_name(topic)
    project_dir = GENERATED_DIR / slug
    frontend_dir = project_dir / "frontend"
    if frontend_dir.exists():
        for child in frontend_dir.iterdir():
            if child.name in {"node_modules", "dist", "package-lock.json"}:
                continue
            if child.is_dir():
                shutil.rmtree(child)
            else:
                child.unlink()
    frontend_dir.mkdir(parents=True, exist_ok=True)

    tables = list(schema.get("tables", []))
    write_text(frontend_dir / "package.json", render_package_json(slug))
    write_text(frontend_dir / "index.html", render_index_html(str(schema["system_name"])))
    write_text(frontend_dir / "vite.config.ts", render_vite_config())
    write_text(frontend_dir / "tsconfig.json", render_tsconfig())
    write_text(frontend_dir / "src" / "main.ts", render_main_ts())
    write_text(frontend_dir / "src" / "App.vue", render_app_vue(str(schema["system_name"]), tables))
    write_text(frontend_dir / "src" / "router" / "index.ts", render_router(tables))
    write_text(frontend_dir / "src" / "api" / "request.ts", render_request_ts())
    write_text(frontend_dir / "src" / "views" / "DashboardView.vue", render_dashboard(str(schema["system_name"]), tables))
    write_text(frontend_dir / "src" / "styles" / "base.css", render_base_css())
    write_text(frontend_dir / "src" / "layouts" / ".gitkeep", "")

    for table in tables:
        write_text(frontend_dir / "src" / "api" / "modules" / f"{table['table_name']}.ts", render_module_api(table))
        write_text(frontend_dir / "src" / "views" / f"{snake_to_pascal(table['table_name'])}View.vue", render_crud_view(table))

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
            "frontend_stage": "crud",
            "frontend_generated_at": int(time.time() * 1000),
        }
    )
    write_text(manifest_path, json.dumps(manifest, ensure_ascii=False, indent=2))
    return manifest
