from __future__ import annotations

import argparse

from bishe_factory.prompts import CLASSIC_TOPICS
from bishe_factory.sql_parser import parse_all_topics, parse_topic_schema


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("topic", nargs="?", help="只解析指定题目；不传则解析全部题目")
    args = parser.parse_args()

    if args.topic:
        schemas = [parse_topic_schema(args.topic)]
    else:
        schemas = parse_all_topics(CLASSIC_TOPICS)

    for schema in schemas:
        print(f"{schema['system_name']}: tables={len(schema['tables'])}")


if __name__ == "__main__":
    main()
