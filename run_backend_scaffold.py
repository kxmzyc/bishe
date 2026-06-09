from __future__ import annotations

import argparse

from bishe_factory.backend_scaffold import scaffold_backend


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("topic")
    parser.add_argument("--compile", action="store_true", help="生成后执行 mvn compile -q")
    parser.add_argument("--java-home", help="显式指定 JDK 目录，用于当前编译进程")
    args = parser.parse_args()

    result = scaffold_backend(args.topic, compile_project=args.compile, java_home=args.java_home)
    manifest = result["manifest"]
    print(f"{manifest['system_name']}: {manifest['backend_dir']}, tables={manifest['tables']}")
    if result["build"]:
        build = result["build"]
        print(f"compile={build['status']}, returncode={build['returncode']}")


if __name__ == "__main__":
    main()
