#!/usr/bin/env python3
"""校验 docs/workflow/feature_list.json 的跨会话纪律（可被 CI / 本地调用）。"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ALLOWED_STATUS = frozenset(
    {"not-started", "in-progress", "done", "blocked"}
)


def validate_feature_list(data: Any) -> list[str]:
    """返回违规列表；空列表表示通过。"""
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["root must be an object"]

    if "active_id" not in data:
        errors.append("missing active_id")
    if "features" not in data:
        errors.append("missing features")
        return errors

    features = data["features"]
    if not isinstance(features, list):
        errors.append("features must be a list")
        return errors

    active_id = data.get("active_id")
    if active_id is not None and not isinstance(active_id, str):
        errors.append("active_id must be null or string")

    ids: list[str] = []
    in_progress: list[str] = []

    for i, item in enumerate(features):
        prefix = f"features[{i}]"
        if not isinstance(item, dict):
            errors.append(f"{prefix}: must be an object")
            continue

        fid = item.get("id")
        if not isinstance(fid, str) or not fid:
            errors.append(f"{prefix}: id must be non-empty string")
        else:
            if fid in ids:
                errors.append(f"{prefix}: duplicate id {fid!r}")
            ids.append(fid)

        status = item.get("status")
        if status not in ALLOWED_STATUS:
            errors.append(
                f"{prefix}: status must be one of {sorted(ALLOWED_STATUS)}"
            )
        if status == "in-progress" and isinstance(fid, str):
            in_progress.append(fid)

        evidence = item.get("evidence")
        if not isinstance(evidence, list):
            errors.append(f"{prefix}: evidence must be a list")
        elif status == "done":
            if not evidence:
                errors.append(f"{prefix}: done requires non-empty evidence")
            else:
                for j, row in enumerate(evidence):
                    ep = f"{prefix}.evidence[{j}]"
                    if not isinstance(row, dict):
                        errors.append(f"{ep}: must be an object")
                        continue
                    for key in ("cmd", "result", "date"):
                        val = row.get(key)
                        if not isinstance(val, str) or not val.strip():
                            errors.append(f"{ep}: {key} must be non-empty string")

    if len(in_progress) > 1:
        errors.append(
            f"at most one in-progress; found {len(in_progress)}: {in_progress}"
        )

    if active_id is None:
        if in_progress:
            errors.append(
                f"active_id is null but in-progress={in_progress!r}"
            )
    else:
        if active_id not in ids:
            errors.append(f"active_id {active_id!r} not in features")
        if len(in_progress) == 0:
            errors.append(
                f"active_id={active_id!r} but no in-progress feature"
            )
        elif in_progress != [active_id]:
            errors.append(
                f"active_id={active_id!r} must match sole in-progress "
                f"{in_progress!r}"
            )

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "path",
        type=Path,
        help="path to feature_list.json",
    )
    args = parser.parse_args(argv)
    try:
        raw = args.path.read_text(encoding="utf-8")
        data = json.loads(raw)
    except OSError as exc:
        print(f"error: cannot read {args.path}: {exc}", file=sys.stderr)
        return 2
    except json.JSONDecodeError as exc:
        print(f"error: invalid JSON: {exc}", file=sys.stderr)
        return 2

    errors = validate_feature_list(data)
    if errors:
        for err in errors:
            print(f"violation: {err}", file=sys.stderr)
        return 1
    print("ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
