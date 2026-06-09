from __future__ import annotations

import argparse
import json

from bishe_factory.config import ROOT_DIR
from bishe_factory.engine import OUTPUT_DIR
from bishe_factory.frontend_scaffold import scaffold_frontend


def load_topics() -> list[str]:
    topics: list[str] = []
    for schema_path in sorted(OUTPUT_DIR.glob("*/schema.json")):
        schema = json.loads(schema_path.read_text(encoding="utf-8-sig"))
        topics.append(str(schema.get("system_name") or schema_path.parent.name))
    return topics


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("topic", nargs="?")
    parser.add_argument("--all", action="store_true", help="为 output 下所有 schema 生成前端骨架")
    args = parser.parse_args()

    if args.all:
        topics = load_topics()
    elif args.topic:
        topics = [args.topic]
    else:
        parser.error("请传入 topic 或 --all")

    for index, topic in enumerate(topics, start=1):
        manifest = scaffold_frontend(topic)
        frontend_dir = ROOT_DIR / str(manifest["frontend_dir"])
        print(f"[{index}/{len(topics)}] {manifest['system_name']}: {frontend_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
