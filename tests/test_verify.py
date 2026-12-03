import json
import subprocess
import sys
from pathlib import Path

VERIFY_DIR = (
    Path(__file__).resolve().parents[1]
    / "skills"
    / "init"
    / "templates"
    / "verify"
    / "scripts"
)
TEMPLATE = VERIFY_DIR / "verify.py"
CHECKER = VERIFY_DIR / "check_feature_list.py"
PLUGIN_CHECKER = Path(__file__).resolve().parents[1] / "scripts" / "check_feature_list.py"


def write_verify(tmp_path: Path, commands: list[str]) -> Path:
    # 用 JSON 嵌入命令，避免引号破坏 Python 源码
    body = TEMPLATE.read_text(encoding="utf-8")
    start = body.index("COMMANDS = [")
    end = body.index("]", start) + 1
    rendered = body[:start] + "COMMANDS = " + json.dumps(commands, ensure_ascii=False) + body[end:]
    path = tmp_path / "verify.py"
    path.write_text(rendered, encoding="utf-8")
    (tmp_path / "check_feature_list.py").write_text(
        CHECKER.read_text(encoding="utf-8"), encoding="utf-8"
    )
    return path


def run_verify(path: Path, cwd: Path):
    env = {**__import__("os").environ, "PYTHONIOENCODING": "utf-8"}
    return subprocess.run(
        [sys.executable, "-I", str(path)],
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
        timeout=20,
        env=env,
    )


def test_template_has_placeholders():
    text = TEMPLATE.read_text(encoding="utf-8")
    assert "{{TEST_CMD}}" in text
    assert "{{LINT_CMD}}" in text
    assert "{{TYPECHECK_CMD}}" in text
    assert "check_feature_list" in text


def test_checker_synced_with_plugin_script():
    assert CHECKER.read_text(encoding="utf-8") == PLUGIN_CHECKER.read_text(
        encoding="utf-8"
    )


def test_no_commands_exits_zero(tmp_path):
    path = write_verify(tmp_path, ["", "", ""])
    r = run_verify(path, tmp_path)
    assert r.returncode == 0
    assert "没有配置验证命令" in (r.stdout or "") + (r.stderr or "")


def test_passing_command_exits_zero(tmp_path):
    path = write_verify(tmp_path, [f"{sys.executable} -c \"raise SystemExit(0)\""])
    r = run_verify(path, tmp_path)
    assert r.returncode == 0, (r.stdout or "") + (r.stderr or "")
    assert "[verify]" in (r.stdout or "")


def test_failing_command_exits_two(tmp_path):
    path = write_verify(
        tmp_path,
        [
            f"{sys.executable} -c \"raise SystemExit(0)\"",
            f"{sys.executable} -c \"raise SystemExit(1)\"",
        ],
    )
    r = run_verify(path, tmp_path)
    assert r.returncode == 2


def test_bad_feature_list_fails_before_commands(tmp_path):
    path = write_verify(
        tmp_path,
        [f"{sys.executable} -c \"raise SystemExit(0)\""],
    )
    wf = tmp_path / "docs" / "workflow"
    wf.mkdir(parents=True)
    (wf / "feature_list.json").write_text(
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
    r = run_verify(path, tmp_path)
    assert r.returncode == 2
    assert "feature_list" in (r.stdout or "") + (r.stderr or "")


def test_good_feature_list_then_commands(tmp_path):
    path = write_verify(
        tmp_path,
        [f"{sys.executable} -c \"raise SystemExit(0)\""],
    )
    wf = tmp_path / "docs" / "workflow"
    wf.mkdir(parents=True)
    (wf / "feature_list.json").write_text(
        json.dumps(
            {
                "active_id": None,
                "features": [
                    {"id": "feat-001", "status": "not-started", "evidence": []}
                ],
            }
        ),
        encoding="utf-8",
    )
    r = run_verify(path, tmp_path)
    assert r.returncode == 0, (r.stdout or "") + (r.stderr or "")
