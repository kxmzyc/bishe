from __future__ import annotations

import json
import re
import time
from pathlib import Path
from typing import Any

from .backend_scaffold import GENERATED_DIR, slugify_system_name, write_text
from .config import ROOT_DIR


BLUEPRINT_PATH = ROOT_DIR / "business_blueprints.json"
REQUIRED_PLAN_FILES = [
    "feature-plan.json",
    "backend-plan.md",
    "frontend-plan.md",
    "smoke-plan.json",
    "audit-plan.md",
]


def load_blueprints() -> dict[str, Any]:
    if not BLUEPRINT_PATH.exists():
        raise FileNotFoundError(f"missing blueprint file: {BLUEPRINT_PATH}")
    blueprints = json.loads(BLUEPRINT_PATH.read_text(encoding="utf-8-sig"))
    if not isinstance(blueprints.get("projects"), dict):
        raise ValueError("business_blueprints.json must contain a projects object")
    return blueprints


def normalize_project_slug(project_slug: str) -> str:
    return slugify_system_name(project_slug)


def _list_value(item: dict[str, Any], field: str) -> list[str]:
    value = item.get(field, [])
    if not isinstance(value, list):
        return []
    return [str(entry) for entry in value]


def _tokens(value: str) -> set[str]:
    return {
        token
        for token in re.split(r"[^a-zA-Z0-9]+", value.lower())
        if len(token) >= 3
    }


def _pick_related(values: list[str], feature: str, index: int) -> str:
    if not values:
        return ""
    feature_words = [
        token
        for token in re.split(r"[^a-zA-Z0-9]+", feature.lower())
        if len(token) >= 3
    ]
    feature_tokens = set(feature_words)
    token_weights: dict[str, int] = {}
    for position, token in enumerate(feature_words):
        token_weights[token] = max(token_weights.get(token, 0), len(feature_words) - position)
    best_index = min(index, len(values) - 1)
    best_score = sum(token_weights[token] for token in feature_tokens & _tokens(values[best_index]))
    for candidate_index, candidate in enumerate(values):
        candidate_tokens = _tokens(candidate)
        score = sum(token_weights[token] for token in feature_tokens & candidate_tokens)
        if score > best_score:
            best_score = score
            best_index = candidate_index
    return values[best_index]


def slugify_feature_name(feature: str) -> str:
    text = feature.strip()
    for separator in [":", " for ", " based on ", " by ", " that ", " with "]:
        pattern = re.compile(re.escape(separator), flags=re.IGNORECASE)
        match = pattern.search(text)
        if match:
            text = text[: match.start()]
            break
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower()
    return slug[:80].rstrip("-") or "business-feature"


def feature_slug_for_index(project_blueprint: dict[str, Any], feature_index: int) -> str:
    features = _list_value(project_blueprint, "non_crud_features")
    base_slug = slugify_feature_name(features[feature_index])
    same_before = [
        index
        for index in range(feature_index)
        if slugify_feature_name(features[index]) == base_slug
    ]
    if same_before:
        return f"{base_slug}-{feature_index}"
    return base_slug


def build_feature_plan(project_slug: str, feature_index: int) -> dict[str, Any]:
    blueprints = load_blueprints()
    project_slug = normalize_project_slug(project_slug)
    projects = blueprints["projects"]
    if project_slug not in projects:
        raise KeyError(f"project slug not found in business_blueprints.json: {project_slug}")

    project_blueprint = projects[project_slug]
    features = _list_value(project_blueprint, "non_crud_features")
    if feature_index < 0 or feature_index >= len(features):
        raise IndexError(
            f"feature index out of range for {project_slug}: {feature_index}, total={len(features)}"
        )

    frontend_pages = _list_value(project_blueprint, "frontend_pages")
    api_focus = _list_value(project_blueprint, "api_focus")
    acceptance_checks = _list_value(project_blueprint, "acceptance_checks")
    feature_slug = feature_slug_for_index(project_blueprint, feature_index)
    feature = features[feature_index]
    acceptance_check = (
        acceptance_checks[feature_index]
        if feature_index < len(acceptance_checks) and len(acceptance_checks) == len(features)
        else _pick_related(acceptance_checks, feature, feature_index)
    )
    return {
        "version": 1,
        "project_slug": project_slug,
        "slug": feature_slug,
        "feature_index": feature_index,
        "system_name": str(project_blueprint.get("system_name") or project_slug),
        "differentiation_goal": str(project_blueprint.get("differentiation_goal") or ""),
        "feature": feature,
        "frontend_page": _pick_related(frontend_pages, feature, feature_index),
        "api_focus": _pick_related(api_focus, feature, feature_index),
        "acceptance_check": acceptance_check,
        "business_flows": _list_value(project_blueprint, "business_flows"),
        "thesis_angles": _list_value(project_blueprint, "thesis_angles"),
        "related_features": features,
        "related_frontend_pages": frontend_pages,
        "related_api_focus": api_focus,
        "related_acceptance_checks": acceptance_checks,
        "source": "business_blueprints.json",
        "stage": "planned",
        "generated_at": int(time.time() * 1000),
    }


def _markdown_list(items: list[str]) -> str:
    return "\n".join(f"- {item}" for item in items) if items else "- TBD"


def render_backend_plan(plan: dict[str, Any]) -> str:
    return f"""# Backend Plan: {plan["feature"]}

Project: `{plan["project_slug"]}`
Feature slug: `{plan["slug"]}`
Stage: `planned`

## API Focus

- `{plan["api_focus"] or "TBD"}`

## Service Boundary

- Add a feature-level controller method for the API focus above.
- Keep generated CRUD controllers as the base data access layer.
- Put domain validation in a service method instead of in the controller.
- Return structured success and rejection information so smoke tests can assert business rules.

## Domain Inputs

{_markdown_list(plan["business_flows"])}

## Acceptance Target

- {plan["acceptance_check"] or "TBD"}

## Future Code Generation Notes

- Generate request/response DTOs only after the exact fields are mapped to `schema.json`.
- Prefer reusing existing entity services and mappers from the generated backend.
- Write smoke evidence to `generated_projects/{plan["project_slug"]}/docs/` after implementation.
"""


def render_frontend_plan(plan: dict[str, Any]) -> str:
    return f"""# Frontend Plan: {plan["frontend_page"] or plan["feature"]}

Project: `{plan["project_slug"]}`
Feature slug: `{plan["slug"]}`
Stage: `planned`

## Page Focus

- Page: `{plan["frontend_page"] or "TBD"}`
- API: `{plan["api_focus"] or "TBD"}`

## User Flow

{_markdown_list(plan["business_flows"])}

## UI Responsibilities

- Provide a dedicated feature page beyond table CRUD.
- Load reference data from existing CRUD APIs when the feature needs selections.
- Surface validation failures as user-visible result messages.
- Keep route, API module, and view names traceable to the feature slug.

## Acceptance Target

- {plan["acceptance_check"] or "TBD"}
"""


def build_smoke_plan(plan: dict[str, Any]) -> dict[str, Any]:
    return {
        "version": 1,
        "project_slug": plan["project_slug"],
        "feature_slug": plan["slug"],
        "feature_index": plan["feature_index"],
        "feature": plan["feature"],
        "stage": "planned",
        "api_focus": plan["api_focus"],
        "frontend_page": plan["frontend_page"],
        "cases": [
            {
                "name": "happy_path",
                "goal": plan["acceptance_check"] or "The feature succeeds with valid domain inputs.",
                "status": "planned",
            },
            {
                "name": "validation_rejection",
                "goal": "Invalid domain inputs are rejected without corrupting existing CRUD data.",
                "status": "planned",
            },
            {
                "name": "frontend_flow",
                "goal": f"{plan['frontend_page'] or 'The feature page'} can call {plan['api_focus'] or 'the feature API'} and display the result.",
                "status": "planned",
            },
        ],
        "evidence_target": f"generated_projects/{plan['project_slug']}/docs/{plan['slug']}-smoke.json",
    }


def render_audit_plan(plan: dict[str, Any]) -> str:
    return f"""# Audit Plan: {plan["feature"]}

Project: `{plan["project_slug"]}`
Feature slug: `{plan["slug"]}`
Stage: `planned`

## Required Planning Artifacts

{_markdown_list(REQUIRED_PLAN_FILES)}

## Current Checks

- `feature-plan.json` contains project slug, feature slug, API focus, frontend page, and acceptance check.
- `backend-plan.md`, `frontend-plan.md`, `smoke-plan.json`, and `audit-plan.md` exist beside the feature plan.
- The project `manifest.json` records this feature under `business_feature_scaffold`.

## Future Implementation Checks

- Backend endpoint exists for `{plan["api_focus"] or "TBD"}`.
- Frontend page exists for `{plan["frontend_page"] or "TBD"}`.
- Smoke evidence proves: {plan["acceptance_check"] or "TBD"}
- `build_log.json` records the implemented feature status after real code generation.
"""


def write_feature_artifacts(plan: dict[str, Any]) -> Path:
    plan_dir = GENERATED_DIR / plan["project_slug"] / "business_features" / plan["slug"]
    write_text(plan_dir / "feature-plan.json", json.dumps(plan, ensure_ascii=False, indent=2))
    write_text(plan_dir / "backend-plan.md", render_backend_plan(plan))
    write_text(plan_dir / "frontend-plan.md", render_frontend_plan(plan))
    write_text(plan_dir / "smoke-plan.json", json.dumps(build_smoke_plan(plan), ensure_ascii=False, indent=2))
    write_text(plan_dir / "audit-plan.md", render_audit_plan(plan))
    return plan_dir


def update_manifest(plan: dict[str, Any], plan_dir: Path) -> dict[str, Any]:
    project_dir = GENERATED_DIR / plan["project_slug"]
    project_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = project_dir / "manifest.json"
    manifest: dict[str, Any] = {}
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))

    feature_record = {
        "stage": "planned",
        "feature_index": plan["feature_index"],
        "slug": plan["slug"],
        "feature": plan["feature"],
        "frontend_page": plan["frontend_page"],
        "api_focus": plan["api_focus"],
        "acceptance_check": plan["acceptance_check"],
        "plan_dir": str(plan_dir.relative_to(ROOT_DIR)),
        "generated_at": plan["generated_at"],
    }
    scaffold_state = manifest.get("business_feature_scaffold", {})
    existing_features = scaffold_state.get("features", [])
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
    next_features.append(feature_record)
    next_features.sort(key=lambda item: int(item.get("feature_index", 0)))

    manifest["business_feature_scaffold"] = {
        "stage": "planned",
        "source": "business_blueprints.json",
        "generated_at": int(time.time() * 1000),
        "features": next_features,
    }
    write_text(manifest_path, json.dumps(manifest, ensure_ascii=False, indent=2))
    return manifest


def scaffold_business_feature(project_slug: str, feature_index: int) -> dict[str, Any]:
    plan = build_feature_plan(project_slug, feature_index)
    plan_dir = write_feature_artifacts(plan)
    manifest = update_manifest(plan, plan_dir)
    return {
        "project_slug": plan["project_slug"],
        "feature_index": plan["feature_index"],
        "slug": plan["slug"],
        "feature": plan["feature"],
        "plan_dir": str(plan_dir.relative_to(ROOT_DIR)),
        "manifest": manifest,
    }


def scaffold_all_business_features(project_slug: str) -> list[dict[str, Any]]:
    blueprints = load_blueprints()
    project_slug = normalize_project_slug(project_slug)
    project_blueprint = blueprints["projects"].get(project_slug)
    if not project_blueprint:
        raise KeyError(f"project slug not found in business_blueprints.json: {project_slug}")
    features = _list_value(project_blueprint, "non_crud_features")
    return [
        scaffold_business_feature(project_slug, feature_index)
        for feature_index in range(len(features))
    ]
