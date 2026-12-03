"""紧急 / pytest 机械落盘 CLI。

日常 init 由智能体按 SKILL 从 scaffold/ 写入，再用 check_init.py 验收。
不要把本文件当作日常入口。
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

import scaffold_lib as lib


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure:
            reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(
        description="紧急机械落盘（日常请用智能体 + check_init.py）"
    )
    parser.add_argument("--target", default=".", help="项目目录（默认当前目录）")
    parser.add_argument("--global", dest="global_install", action="store_true")
    parser.add_argument("--apply", action="store_true", help="确认写盘（默认只打印计划）")
    parser.add_argument("--dry-run", action="store_true", help="只打印计划（默认行为）")
    parser.add_argument("--agents", "--hosts", dest="agents", default="agents")
    parser.add_argument("--trust-venv", action="store_true")
    parser.add_argument("--with-gitignore", action="store_true")
    parser.add_argument("--with-verify", action="store_true")
    args = parser.parse_args(argv)
    dry_run = not (args.apply and not args.dry_run)

    if args.global_install:
        return lib.init_global(dry_run)
    return lib.init_project(
        Path(args.target).resolve(),
        dry_run,
        lib.parse_agents(args.agents),
        args.trust_venv,
        args.with_gitignore,
        args.with_verify,
    )


if __name__ == "__main__":
    sys.exit(main())
