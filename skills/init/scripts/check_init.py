"""验收 agentic-swe init 结果（智能体落盘后的检查门禁）。

用法：
  python -I check_init.py --target <项目> --agents <选择> [--with-verify] [--with-gitignore]
  python -I check_init.py --target <项目> --list --agents <选择> ...
  python -I check_init.py --global [--list]
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

import init as scaffold  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure:
            reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="验收 agentic-swe 初始化结果")
    parser.add_argument("--target", default=".", help="项目目录（默认当前目录）")
    parser.add_argument("--global", dest="global_install", action="store_true")
    parser.add_argument(
        "--list",
        action="store_true",
        help="只打印应存在的相对路径，不验收",
    )
    parser.add_argument(
        "--agents",
        "--hosts",
        dest="agents",
        default="agents",
        help="宿主适配层：claude,cursor,agents,codex,all（默认 agents）",
    )
    parser.add_argument("--with-gitignore", action="store_true")
    parser.add_argument("--with-verify", action="store_true")
    args = parser.parse_args(argv)

    if args.global_install:
        config = Path(os.environ.get("CLAUDE_CONFIG_DIR") or (Path.home() / ".claude"))
        paths = scaffold.expected_global_relpaths()
        if args.list:
            for rel in paths:
                print(rel)
            return 0
        errors = scaffold.check_global(config)
        if errors:
            print(f"[check_init] FAIL ({config})", file=sys.stderr)
            for err in errors:
                print(f"  - {err}", file=sys.stderr)
            return 1
        print(f"[check_init] OK ({config}) {len(paths)} files")
        return 0

    agents = scaffold.parse_agents(args.agents)
    target = Path(args.target).resolve()
    paths = scaffold.expected_project_relpaths(
        agents,
        with_verify=args.with_verify,
        with_gitignore=args.with_gitignore,
    )
    if args.list:
        for rel in paths:
            print(rel)
        return 0

    errors = scaffold.check_project(
        target,
        agents,
        with_verify=args.with_verify,
        with_gitignore=args.with_gitignore,
    )
    if errors:
        print(f"[check_init] FAIL ({target})", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1
    print(f"[check_init] OK ({target}) {len(paths)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
