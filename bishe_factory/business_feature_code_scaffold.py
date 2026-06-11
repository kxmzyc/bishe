from __future__ import annotations

import json
import re
import time
from pathlib import Path
from typing import Any

from .backend_scaffold import BACKEND_PACKAGE, GENERATED_DIR, snake_to_camel, write_text
from .config import ROOT_DIR


CODE_SCAFFOLD_FILE_PATTERNS = [
    "code-scaffold.json",
    "README.md",
    "backend/{class_name}Request.java",
    "backend/{class_name}Result.java",
    "backend/{class_name}Service.java",
    "backend/{class_name}Controller.java",
    "frontend/{feature_snake}.ts",
    "frontend/{class_name}View.vue",
    "frontend/route-snippet.ts",
    "smoke/smoke-template.json",
]


def feature_plan_path(project_slug: str, feature_slug: str) -> Path:
    return GENERATED_DIR / project_slug / "business_features" / feature_slug / "feature-plan.json"


def load_feature_plan(project_slug: str, feature_slug: str) -> dict[str, Any]:
    path = feature_plan_path(project_slug, feature_slug)
    if not path.exists():
        raise FileNotFoundError(f"missing feature-plan.json: {path}")
    plan = json.loads(path.read_text(encoding="utf-8-sig"))
    if not plan.get("project_slug") or not plan.get("slug"):
        raise ValueError(f"invalid feature plan: {path}")
    return plan


def feature_slug_by_index(project_slug: str, feature_index: int) -> str:
    feature_root = GENERATED_DIR / project_slug / "business_features"
    if not feature_root.exists():
        raise FileNotFoundError(f"missing business feature directory: {feature_root}")
    for plan_path in sorted(feature_root.glob("*/feature-plan.json")):
        plan = json.loads(plan_path.read_text(encoding="utf-8-sig"))
        if int(plan.get("feature_index", -1)) == feature_index:
            return str(plan["slug"])
    raise IndexError(f"feature index not found for {project_slug}: {feature_index}")


def feature_class_name(feature_slug: str) -> str:
    return "".join(part.capitalize() for part in re.split(r"[^a-zA-Z0-9]+", feature_slug) if part)


def feature_var_name(feature_slug: str) -> str:
    class_name = feature_class_name(feature_slug)
    return class_name[:1].lower() + class_name[1:]


def feature_snake_name(feature_slug: str) -> str:
    return re.sub(r"[^a-zA-Z0-9]+", "_", feature_slug).strip("_").lower()


def required_code_scaffold_files(feature_slug: str) -> list[str]:
    return [
        pattern.format(
            class_name=feature_class_name(feature_slug),
            feature_snake=feature_snake_name(feature_slug),
        )
        for pattern in CODE_SCAFFOLD_FILE_PATTERNS
    ]


def parse_api_focus(api_focus: str) -> tuple[str, str]:
    parts = api_focus.strip().split(maxsplit=1)
    if len(parts) == 2 and parts[0].upper() in {"GET", "POST", "PUT", "PATCH", "DELETE"}:
        return parts[0].upper(), parts[1]
    return "POST", api_focus.strip() or "/api/business-feature"


def split_api_path(path: str) -> tuple[str, str]:
    clean_path = path if path.startswith("/") else f"/{path}"
    segments = [segment for segment in clean_path.split("/") if segment]
    if len(segments) <= 2:
        return clean_path, ""
    class_path = "/" + "/".join(segments[:2])
    method_path = "/" + "/".join(segments[2:])
    return class_path, method_path


def frontend_api_path(path: str) -> str:
    clean_path = path if path.startswith("/") else f"/{path}"
    if clean_path == "/api":
        return "/"
    if clean_path.startswith("/api/"):
        return clean_path[4:]
    return clean_path


def java_annotation(http_method: str, method_path: str) -> str:
    suffix = f'("{method_path}")' if method_path else ""
    return {
        "GET": f"@GetMapping{suffix}",
        "POST": f"@PostMapping{suffix}",
        "PUT": f"@PutMapping{suffix}",
        "PATCH": f"@PatchMapping{suffix}",
        "DELETE": f"@DeleteMapping{suffix}",
    }.get(http_method.upper(), f"@PostMapping{suffix}")


def render_request_java(class_name: str, plan: dict[str, Any]) -> str:
    return f"""package {BACKEND_PACKAGE}.business;

/**
 * Request skeleton for {plan["feature"]}.
 */
public class {class_name}Request {{

    private Long businessId;
    private String remark;

    public Long getBusinessId() {{
        return businessId;
    }}

    public void setBusinessId(Long businessId) {{
        this.businessId = businessId;
    }}

    public String getRemark() {{
        return remark;
    }}

    public void setRemark(String remark) {{
        this.remark = remark;
    }}
}}
"""


def render_result_java(class_name: str, plan: dict[str, Any]) -> str:
    return f"""package {BACKEND_PACKAGE}.business;

import java.util.ArrayList;
import java.util.List;

/**
 * Result skeleton for {plan["feature"]}.
 */
public class {class_name}Result {{

    private boolean accepted;
    private String message;
    private List<String> validationMessages = new ArrayList<>();

    public boolean isAccepted() {{
        return accepted;
    }}

    public void setAccepted(boolean accepted) {{
        this.accepted = accepted;
    }}

    public String getMessage() {{
        return message;
    }}

    public void setMessage(String message) {{
        this.message = message;
    }}

    public List<String> getValidationMessages() {{
        return validationMessages;
    }}

    public void setValidationMessages(List<String> validationMessages) {{
        this.validationMessages = validationMessages;
    }}
}}
"""


def render_service_java(class_name: str, plan: dict[str, Any]) -> str:
    todo_message = json.dumps(
        f"TODO: implement domain rules for {plan['acceptance_check']}",
        ensure_ascii=False,
    )
    return f"""package {BACKEND_PACKAGE}.business;

import org.springframework.stereotype.Service;

/**
 * Service skeleton for {plan["feature"]}.
 */
@Service
public class {class_name}Service {{

    public {class_name}Result execute({class_name}Request request) {{
        {class_name}Result result = new {class_name}Result();
        result.setAccepted(false);
        result.setMessage({todo_message});
        result.getValidationMessages().add("TODO: map request fields to schema.json and generated services.");
        return result;
    }}
}}
"""


def render_controller_java(class_name: str, plan: dict[str, Any]) -> str:
    http_method, api_path = parse_api_focus(str(plan.get("api_focus") or ""))
    class_path, method_path = split_api_path(api_path)
    annotation = java_annotation(http_method, method_path)
    request_param = "" if http_method == "GET" else f"@RequestBody {class_name}Request request"
    request_value = f"new {class_name}Request()" if http_method == "GET" else "request"
    imports = [
        f"import {BACKEND_PACKAGE}.common.Result;",
        "import org.springframework.web.bind.annotation.RequestMapping;",
        "import org.springframework.web.bind.annotation.RestController;",
    ]
    if http_method == "GET":
        imports.append("import org.springframework.web.bind.annotation.GetMapping;")
    elif http_method == "POST":
        imports.append("import org.springframework.web.bind.annotation.PostMapping;")
        imports.append("import org.springframework.web.bind.annotation.RequestBody;")
    elif http_method == "PUT":
        imports.append("import org.springframework.web.bind.annotation.PutMapping;")
        imports.append("import org.springframework.web.bind.annotation.RequestBody;")
    elif http_method == "PATCH":
        imports.append("import org.springframework.web.bind.annotation.PatchMapping;")
        imports.append("import org.springframework.web.bind.annotation.RequestBody;")
    elif http_method == "DELETE":
        imports.append("import org.springframework.web.bind.annotation.DeleteMapping;")
    return f"""package {BACKEND_PACKAGE}.business;

{chr(10).join(imports)}

/**
 * Controller skeleton for {plan["feature"]}.
 */
@RestController
@RequestMapping("{class_path}")
public class {class_name}Controller {{

    private final {class_name}Service service;

    public {class_name}Controller({class_name}Service service) {{
        this.service = service;
    }}

    {annotation}
    public Result<{class_name}Result> execute({request_param}) {{
        return Result.success(service.execute({request_value}));
    }}
}}
"""


def render_feature_api_ts(class_name: str, plan: dict[str, Any]) -> str:
    http_method, api_path = parse_api_focus(str(plan.get("api_focus") or ""))
    api_path = frontend_api_path(api_path)
    method = http_method.lower()
    api_call = (
        f"request.get(apiPath, {{ params: data }})"
        if method == "get"
        else f"request.{method}(apiPath, data)"
    )
    export_name = f"{feature_var_name(str(plan['slug']))}Api"
    return f"""import {{ request }} from '@/api/request'

const apiPath = {json.dumps(api_path)}

export interface {class_name}Request {{
  businessId?: number
  remark?: string
}}

export interface {class_name}Result {{
  accepted: boolean
  message?: string
  validationMessages?: string[]
}}

export const {export_name} = {{
  execute(data: {class_name}Request) {{
    return {api_call}
  }},
}}
"""


def render_feature_view_vue(class_name: str, plan: dict[str, Any]) -> str:
    export_name = f"{feature_var_name(str(plan['slug']))}Api"
    module_name = feature_snake_name(str(plan["slug"]))
    return f"""<template>
  <section class="business-feature-page">
    <div class="page-heading">
      <div>
        <p>{plan["slug"]}</p>
        <h2>{plan["frontend_page"]}</h2>
      </div>
      <el-tag type="warning" effect="plain">Code Scaffold</el-tag>
    </div>

    <el-alert
      type="info"
      show-icon
      :closable="false"
      title="{plan["acceptance_check"]}"
    />

    <el-form label-width="120px" class="feature-form">
      <el-form-item label="Business ID">
        <el-input-number v-model="form.businessId" :min="1" />
      </el-form-item>
      <el-form-item label="Remark">
        <el-input v-model="form.remark" type="textarea" :rows="3" />
      </el-form-item>
      <el-form-item>
        <el-button type="primary" :loading="loading" @click="submit">Run Feature</el-button>
      </el-form-item>
    </el-form>

    <pre v-if="result" class="feature-result">{{{{ JSON.stringify(result, null, 2) }}}}</pre>
  </section>
</template>

<script setup lang="ts">
import {{ reactive, ref }} from 'vue'
import {{ ElMessage }} from 'element-plus'
import {{ {export_name}, type {class_name}Result }} from '@/api/modules/{module_name}'

const loading = ref(false)
const result = ref<{class_name}Result>()
const form = reactive({{
  businessId: 1,
  remark: '',
}})

async function submit() {{
  loading.value = true
  try {{
    const response = await {export_name}.execute(form) as any
    result.value = response?.data ?? response
    ElMessage.success('Feature request completed')
  }} finally {{
    loading.value = false
  }}
}}
</script>
"""


def render_route_snippet(class_name: str, plan: dict[str, Any]) -> str:
    route_name = snake_to_camel(str(plan["slug"]).replace("-", "_"))
    return f"""// Add this route to frontend/src/router/index.ts after moving the view into src/views.
{{
  path: '/{plan["slug"]}',
  name: '{route_name}',
  component: () => import('@/views/{class_name}View.vue'),
}},
"""


def build_smoke_template(plan: dict[str, Any]) -> dict[str, Any]:
    return {
        "version": 1,
        "project_slug": plan["project_slug"],
        "feature_slug": plan["slug"],
        "stage": "code_skeleton",
        "api_focus": plan["api_focus"],
        "acceptance_check": plan["acceptance_check"],
        "cases": [
            {"name": "valid_request", "expected": "accepted result after domain rules are implemented"},
            {"name": "invalid_request", "expected": "structured validation rejection"},
            {"name": "frontend_request", "expected": "feature page displays API result"},
        ],
    }


def render_readme(plan: dict[str, Any]) -> str:
    files = required_code_scaffold_files(str(plan["slug"]))
    return f"""# Code Scaffold: {plan["feature"]}

This directory contains template code generated from `feature-plan.json`.

It is not copied into the live backend or frontend automatically. Review and merge it after mapping request fields to `schema.json` and the generated CRUD services.

## Files

{chr(10).join(f"- `{item}`" for item in files)}

## Acceptance Target

- {plan["acceptance_check"]}
"""


def write_code_scaffold(plan: dict[str, Any]) -> Path:
    class_name = feature_class_name(str(plan["slug"]))
    feature_snake = feature_snake_name(str(plan["slug"]))
    files = required_code_scaffold_files(str(plan["slug"]))
    code_dir = GENERATED_DIR / plan["project_slug"] / "business_features" / plan["slug"] / "code_scaffold"
    generated_at = int(time.time() * 1000)
    write_text(code_dir / "backend" / f"{class_name}Request.java", render_request_java(class_name, plan))
    write_text(code_dir / "backend" / f"{class_name}Result.java", render_result_java(class_name, plan))
    write_text(code_dir / "backend" / f"{class_name}Service.java", render_service_java(class_name, plan))
    write_text(code_dir / "backend" / f"{class_name}Controller.java", render_controller_java(class_name, plan))
    write_text(code_dir / "frontend" / f"{feature_snake}.ts", render_feature_api_ts(class_name, plan))
    write_text(code_dir / "frontend" / f"{class_name}View.vue", render_feature_view_vue(class_name, plan))
    write_text(code_dir / "frontend" / "route-snippet.ts", render_route_snippet(class_name, plan))
    write_text(code_dir / "smoke" / "smoke-template.json", json.dumps(build_smoke_template(plan), ensure_ascii=False, indent=2))
    write_text(code_dir / "README.md", render_readme(plan))
    summary = {
        "version": 1,
        "stage": "code_skeleton",
        "project_slug": plan["project_slug"],
        "feature_slug": plan["slug"],
        "feature_index": plan["feature_index"],
        "feature": plan["feature"],
        "api_focus": plan["api_focus"],
        "frontend_page": plan["frontend_page"],
        "acceptance_check": plan["acceptance_check"],
        "integration_mode": "template_only",
        "generated_at": generated_at,
        "files": files,
    }
    write_text(code_dir / "code-scaffold.json", json.dumps(summary, ensure_ascii=False, indent=2))
    return code_dir


def update_manifest(plan: dict[str, Any], code_dir: Path) -> dict[str, Any]:
    manifest_path = GENERATED_DIR / plan["project_slug"] / "manifest.json"
    manifest: dict[str, Any] = {}
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))

    record = {
        "stage": "code_skeleton",
        "feature_index": plan["feature_index"],
        "slug": plan["slug"],
        "api_focus": plan["api_focus"],
        "frontend_page": plan["frontend_page"],
        "code_dir": str(code_dir.relative_to(ROOT_DIR)),
        "generated_at": int(time.time() * 1000),
    }
    state = manifest.get("business_feature_code_scaffold", {})
    existing_features = state.get("features", []) if isinstance(state, dict) else []
    if not isinstance(existing_features, list):
        existing_features = []
    next_features = [
        item
        for item in existing_features
        if not (
            isinstance(item, dict)
            and (
                item.get("feature_index") == plan["feature_index"]
                or item.get("slug") == plan["slug"]
            )
        )
    ]
    next_features.append(record)
    next_features.sort(key=lambda item: int(item.get("feature_index", 0)))
    manifest["business_feature_code_scaffold"] = {
        "stage": "code_skeleton",
        "source": "business_features/*/feature-plan.json",
        "generated_at": int(time.time() * 1000),
        "features": next_features,
    }
    write_text(manifest_path, json.dumps(manifest, ensure_ascii=False, indent=2))
    return manifest


def scaffold_feature_code(project_slug: str, feature_slug: str) -> dict[str, Any]:
    plan = load_feature_plan(project_slug, feature_slug)
    code_dir = write_code_scaffold(plan)
    manifest = update_manifest(plan, code_dir)
    return {
        "project_slug": plan["project_slug"],
        "feature_index": plan["feature_index"],
        "slug": plan["slug"],
        "code_dir": str(code_dir.relative_to(ROOT_DIR)),
        "manifest": manifest,
    }
