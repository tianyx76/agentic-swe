from pathlib import Path

G = (
    Path(__file__).resolve().parents[1]
    / "skills"
    / "init"
    / "templates"
    / "global"
)


def test_claude_md_has_lanes_and_entries():
    text = (G / "CLAUDE.md").read_text(encoding="utf-8")
    for token in [
        "L1",
        "L2",
        "L3",
        "agentic-swe:spec",
        "`execute`",
        "`review`",
        "/review-pr",
        "同一变更",
        "与语言无关",
        "不以文件数量为准",
    ]:
        assert token in text, token
    assert len(text.splitlines()) <= 70


def test_rules_are_small_and_named():
    for name in ["python.md", "git.md", "testing.md"]:
        lines = (G / "rules" / name).read_text(encoding="utf-8").splitlines()
        assert lines and lines[0].startswith("#")
        assert len(lines) <= 40, name


def test_lessons_has_no_pending_todos():
    text = (G / "lessons.md").read_text(encoding="utf-8")
    assert "TODO" not in text


def test_feature_entry_is_spec():
    text = (G / "CLAUDE.md").read_text(encoding="utf-8")
    assert "非 L1 的功能请求从 `agentic-swe:spec` 开始" in text


def test_git_rule_uses_full_verification():
    text = (G / "rules" / "git.md").read_text(encoding="utf-8")
    assert "完整验证" in text