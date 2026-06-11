from __future__ import annotations

import argparse

from bishe_factory.business_feature_code_scaffold import (
    feature_slug_by_index,
    scaffold_feature_code,
)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("project_slug")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--feature-index", type=int, help="generate code scaffold for one planned feature")
    group.add_argument("--feature-slug", help="generate code scaffold for one planned feature slug")
    args = parser.parse_args()

    feature_slug = args.feature_slug
    if feature_slug is None:
        feature_slug = feature_slug_by_index(args.project_slug, args.feature_index)

    result = scaffold_feature_code(args.project_slug, feature_slug)
    print(
        f"{result['project_slug']} feature[{result['feature_index']}] "
        f"{result['slug']}: {result['code_dir']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
