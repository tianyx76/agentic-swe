import importlib.util
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (
    ROOT
    / "skills"
    / "init"
    / "templates"
    / "verify"
    / "scripts"
    / "check_feature_list.py"
)


def load_mod():
    spec = importlib.util.spec_from_file_location("check_feature_list", SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_template_feature_list_passes():
    mod = load_mod()
    data = json.loads(
        (
            ROOT
            / "skills"
            / "init"
            / "templates"
            / "core"
            / "docs"
            / "workflow"
            / "feature_list.json"
        ).read_text(encoding="utf-8")
    )
    assert mod.validate_feature_list(data) == []


def test_done_without_evidence_fails():
    mod = load_mod()
    data = {
        "active_id": None,
        "features": [
            {
                "id": "feat-001",
                "name": "x",
                "status": "done",
                "dependencies": [],
                "spec": "",
                "plan": "",
                "evidence": [],
            }
        ],
    }
    errors = mod.validate_feature_list(data)
    assert any("non-empty evidence" in e for e in errors)


def test_two_in_progress_fails():
    mod = load_mod()
    data = {
        "active_id": "feat-001",
        "features": [
            {
                "id": "feat-001",
                "name": "a",
                "status": "in-progress",
                "dependencies": [],
                "spec": "",
                "plan": "",
                "evidence": [],
            },
            {
                "id": "feat-002",
                "name": "b",
                "status": "in-progress",
                "dependencies": [],
                "spec": "",
                "plan": "",
                "evidence": [],
            },
        ],
    }
    errors = mod.validate_feature_list(data)
    assert any("at most one in-progress" in e for e in errors)


def test_active_id_mismatch_fails():
    mod = load_mod()
    data = {
        "active_id": "feat-002",
        "features": [
            {
                "id": "feat-001",
                "name": "a",
                "status": "in-progress",
                "dependencies": [],
                "spec": "",
                "plan": "",
                "evidence": [],
            },
            {
                "id": "feat-002",
                "name": "b",
                "status": "not-started",
                "dependencies": [],
                "spec": "",
                "plan": "",
                "evidence": [],
            },
        ],
    }
    errors = mod.validate_feature_list(data)
    assert any("must match sole in-progress" in e for e in errors)


def test_valid_in_progress_and_done_pass():
    mod = load_mod()
    data = {
        "active_id": "feat-002",
        "features": [
            {
                "id": "feat-001",
                "name": "a",
                "status": "done",
                "dependencies": [],
                "spec": "i",
                "plan": "p",
                "evidence": [
                    {
                        "cmd": "uv run pytest -q",
                        "result": "exit 0; 3 passed",
                        "date": "2026-12-02",
                    }
                ],
            },
            {
                "id": "feat-002",
                "name": "b",
                "status": "in-progress",
                "dependencies": ["feat-001"],
                "spec": "i2",
                "plan": "p2",
                "evidence": [],
            },
        ],
    }
    assert mod.validate_feature_list(data) == []


def test_cli_exit_codes(tmp_path):
    good = tmp_path / "good.json"
    good.write_text(
        json.dumps(
            {
                "active_id": None,
                "features": [
                    {
                        "id": "feat-001",
                        "status": "not-started",
                        "evidence": [],
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    bad = tmp_path / "bad.json"
    bad.write_text(
        json.dumps(
            {
                "active_id": None,
                "features": [
                    {"id": "feat-001", "status": "done", "evidence": []}
                ],
            }
        ),
        encoding="utf-8",
    )
    ok = subprocess.run(
        [sys.executable, "-I", str(SCRIPT), str(good)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert ok.returncode == 0, ok.stderr
    fail = subprocess.run(
        [sys.executable, "-I", str(SCRIPT), str(bad)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert fail.returncode == 1
