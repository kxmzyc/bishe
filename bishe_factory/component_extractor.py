from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .asset_engine import ASSET_DIR


CODE_BLOCK_RE = re.compile(r"```([A-Za-z0-9_+-]*)\s*\n(.*?)```", re.DOTALL)
JAVA_TYPE_RE = re.compile(
    r"\b(?:public\s+)?(?:abstract\s+)?(?:class|interface|enum|record)\s+([A-Za-z_][A-Za-z0-9_]*)"
)
PACKAGE_RE = re.compile(r"^\s*package\s+([A-Za-z_][A-Za-z0-9_.]*);", re.MULTILINE)
XML_ROOT_RE = re.compile(r"<([A-Za-z_:][A-Za-z0-9_.:-]*)[\s>]")


@dataclass
class ExtractStats:
    component: str
    classes: int
    xmls: int
    yamls: int
    snippets: int


def normalize_base_package(code: str) -> tuple[str | None, str]:
    match = PACKAGE_RE.search(code)
    if not match:
        return None, code.strip() + "\n"

    package_name = match.group(1)
    parts = package_name.split(".")
    subpackage = ".".join(parts[3:]) if len(parts) > 3 else ""
    placeholder = "{{BASE_PACKAGE}}" + (f".{subpackage}" if subpackage else "")
    rewritten = PACKAGE_RE.sub(f"package {placeholder};", code, count=1).strip() + "\n"
    return placeholder, rewritten


def extract_java_block(code: str) -> dict[str, Any] | None:
    type_match = JAVA_TYPE_RE.search(code)
    if not type_match:
        return None

    class_name = type_match.group(1)
    package_placeholder, rewritten = normalize_base_package(code)
    return {
        "type": "java",
        "filename": f"{class_name}.java",
        "class_name": class_name,
        "package_placeholder": package_placeholder or "{{BASE_PACKAGE}}",
        "content": rewritten,
    }


def infer_xml_filename(code: str, index: int) -> str:
    lowered = code.lower()
    if "<project" in lowered:
        return "pom.xml"
    if "<mapper" in lowered:
        namespace_match = re.search(r'namespace="([^"]+)"', code)
        if namespace_match:
            name = namespace_match.group(1).split(".")[-1]
            return f"{name}.xml"
        return f"mapper-{index}.xml"
    if "configuration" in lowered:
        return f"configuration-{index}.xml"
    root = XML_ROOT_RE.search(code)
    return f"{root.group(1).replace(':', '-') if root else 'snippet'}-{index}.xml"


def extract_blocks(markdown: str) -> dict[str, list[dict[str, Any]]]:
    result: dict[str, list[dict[str, Any]]] = {
        "classes": [],
        "xmls": [],
        "yamls": [],
        "snippets": [],
    }
    seen_java: set[str] = set()

    for index, match in enumerate(CODE_BLOCK_RE.finditer(markdown), start=1):
        lang = (match.group(1) or "text").strip().lower()
        code = match.group(2).strip()
        if not code:
            continue

        if lang == "java":
            java_block = extract_java_block(code)
            if java_block:
                filename = java_block["filename"]
                if filename in seen_java:
                    filename = f"{filename.removesuffix('.java')}_{index}.java"
                    java_block["filename"] = filename
                seen_java.add(filename)
                result["classes"].append(java_block)
            else:
                result["snippets"].append(
                    {"type": "java_snippet", "language": lang, "index": index, "content": code + "\n"}
                )
        elif lang in {"xml", "pom"}:
            result["xmls"].append(
                {
                    "type": "xml",
                    "filename": infer_xml_filename(code, index),
                    "language": lang,
                    "content": code + "\n",
                }
            )
        elif lang in {"yaml", "yml"}:
            result["yamls"].append(
                {
                    "type": "yaml",
                    "filename": f"application-{index}.yml",
                    "language": lang,
                    "content": code + "\n",
                }
            )
        else:
            result["snippets"].append(
                {"type": "snippet", "language": lang, "index": index, "content": code + "\n"}
            )

    return result


def extract_component(component_dir: Path) -> ExtractStats:
    artifact_path = component_dir / "artifact.md"
    if not artifact_path.exists():
        raise FileNotFoundError(f"缺少 artifact.md: {component_dir}")

    markdown = artifact_path.read_text(encoding="utf-8-sig")
    blocks = extract_blocks(markdown)
    payload = {
        "component": component_dir.name,
        "source": "artifact.md",
        "classes": blocks["classes"],
        "xmls": blocks["xmls"],
        "yamls": blocks["yamls"],
        "snippets": blocks["snippets"],
    }
    (component_dir / "code_blocks.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return ExtractStats(
        component=component_dir.name,
        classes=len(blocks["classes"]),
        xmls=len(blocks["xmls"]),
        yamls=len(blocks["yamls"]),
        snippets=len(blocks["snippets"]),
    )


def extract_all_components() -> list[ExtractStats]:
    if not ASSET_DIR.exists():
        return []
    stats: list[ExtractStats] = []
    for component_dir in sorted(path for path in ASSET_DIR.iterdir() if path.is_dir()):
        if (component_dir / "artifact.md").exists():
            stats.append(extract_component(component_dir))
    return stats


def main() -> None:
    stats = extract_all_components()
    for item in stats:
        print(
            f"{item.component}: classes={item.classes}, "
            f"xmls={item.xmls}, yamls={item.yamls}, snippets={item.snippets}"
        )


if __name__ == "__main__":
    main()
