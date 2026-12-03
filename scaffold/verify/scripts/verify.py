"""跨栈验证：先查 feature_list 纪律，再按 init 写入的命令顺序执行。

缺命令则跳过；纪律或命令失败返回 2；没有任何可跑命令且无 feature_list 返回 0。
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

COMMANDS = [
    "{{TEST_CMD}}",
    "{{LINT_CMD}}",
    "{{TYPECHECK_CMD}}",
]

FEATURE_LIST = Path("docs/workflow/feature_list.json")


def check_feature_list() -> int:
    """无文件则跳过；违规返回 2。"""
    if not FEATURE_LIST.is_file():
        return 0
    checker = Path(__file__).resolve().parent / "check_feature_list.py"
    if not checker.is_file():
        print(
            f"[verify] missing {checker.name}; skip feature_list check",
            file=sys.stderr,
        )
        return 0
    print(f"[verify] feature_list {FEATURE_LIST}")
    result = subprocess.run(
        [sys.executable, "-I", str(checker), str(FEATURE_LIST)],
        check=False,
    )
    return 2 if result.returncode != 0 else 0


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure:
            reconfigure(encoding="utf-8")

    discipline = check_feature_list()
    if discipline != 0:
        return discipline

    failed = False
    ran = False
    for raw in COMMANDS:
        cmd = raw.strip()
        if not cmd:
            continue
        ran = True
        print(f"[verify] {cmd}")
        result = subprocess.run(cmd, shell=True, check=False)
        if result.returncode != 0:
            failed = True
            break
    if not ran and not FEATURE_LIST.is_file():
        print(
            "没有配置验证命令；请在 AGENTS.md 填写后重新生成 --with-verify",
            file=sys.stderr,
        )
        return 0
    return 2 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
