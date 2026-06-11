from __future__ import annotations

import argparse

from bishe_factory.business_feature_scaffold import (
    scaffold_all_business_features,
    scaffold_business_feature,
)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("project_slug")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--feature-index", type=int, help="generate one business feature plan")
    group.add_argument("--all", action="store_true", help="generate all feature plans for the project")
    args = parser.parse_args()

    if args.all:
        results = scaffold_all_business_features(args.project_slug)
    else:
        results = [scaffold_business_feature(args.project_slug, args.feature_index)]

    for index, result in enumerate(results, start=1):
        print(
            f"[{index}/{len(results)}] {result['project_slug']} "
            f"feature[{result['feature_index']}] {result['slug']}: {result['plan_dir']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
