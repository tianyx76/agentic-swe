import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "scaffold"
CORE = ROOT / "core"
CLAUDE = ROOT / "claude"
CURSOR = ROOT / "cursor"
VERIFY = ROOT / "verify"


def test_scaffold_layout():
    for rel in [
        "core/AGENTS.md",
        "core/.gitignore",
        "core/docs/workflow/progress.md",
        "core/docs/workflow/feature_list.json",
        "core/docs/workflow/HANDOFF.md",
        "claude/CLAUDE.md",
        "claude/.claude/settings.json",
        "cursor/.cursor/rules/agentic-swe.mdc",
        "verify/scripts/verify.py",
        "verify/scripts/check_feature_list.py",
        "global/CLAUDE.md",
    ]:
        assert (ROOT / rel).exists(), rel
    assert not (ROOT / "project").exists()
    assert ROOT.name == "scaffold"


def test_skill_references_exist():
    root = Path(__file__).resolve().parents[1] / "skills"
    for rel in [
        "using-agentic-swe/references/startup.md",
        "using-agentic-swe/references/evidence.md",
        "execute/references/antipatterns.md",
        "review/references/antipatterns.md",
        "review/references/report.md",
        "spec/references/shape.md",
        "plan/references/shape.md",
    ]:
        assert (root / rel).exists(), rel
    assert not (
        root / "using-agentic-swe" / "references" / "memory.md"
    ).exists()


def test_project_claude_md_is_short():
    text = (CLAUDE / "CLAUDE.md").read_text(encoding="utf-8").strip()
    assert text == "项目规则在 AGENTS.md 中。"
    assert len(text.splitlines()) <= 5


def test_agents_md_has_workflow():
    text = (CORE / "AGENTS.md").read_text(encoding="utf-8")
    assert "## 启动" in text and "## 收尾" in text
    assert "## 完成定义" in text
    assert "L1" in text and "L2" in text and "L3" in text
    assert "docs/workflow/progress.md" in text
    assert "docs/workflow/feature_list.json" in text
    assert "active_id" in text
    assert "{{VERIFY_CMD}}" in text
    assert "同一变更交付面" in text
    assert "配置" in text and "CI" in text
    assert "与语言无关" in text
    assert "评审" in text and "子 agent" in text
    assert "不自我审查" in text


def test_readme_has_scope_and_security():
    text = (
        Path(__file__).resolve().parents[1] / "README.md"
    ).read_text(encoding="utf-8")
    assert "范围" in text
    assert "安全" in text
    assert "不做" in text
    assert "check_feature_list" in text
    assert "打 tag" not in text
    assert "semver" not in text.lower()
    assert "通用性" in text or "技术栈无关" in text
    assert "同一变更交付面" in text
    assert "子 agent" in text


def test_feature_list_schema():
    data = json.loads(
        (CORE / "docs" / "workflow" / "feature_list.json").read_text(encoding="utf-8")
    )
    assert data["active_id"] is None
    assert len(data["features"]) >= 1
    item = data["features"][0]
    for key in ("id", "name", "status", "dependencies", "spec", "plan", "evidence"):
        assert key in item, key
    assert item["status"] == "not-started"
    assert isinstance(item["evidence"], list)
    assert item["evidence"] == []


def test_progress_is_structured():
    text = (CORE / "docs" / "workflow" / "progress.md").read_text(encoding="utf-8")
    for token in [
        "进度与会话交接",
        "会话日志",
        "当前状态",
        "Active Feature",
        "当前交接",
        "关键决策",
        "本会话改动的文件",
        "验证结果",
        "下次启动",
        "计划",
    ]:
        assert token in text, token
    assert "压缩指令" not in text
    agents = (CORE / "AGENTS.md").read_text(encoding="utf-8")
    assert "上下文压缩" in agents


def test_handoff_template_fields():
    text = (CORE / "docs" / "workflow" / "HANDOFF.md").read_text(encoding="utf-8")
    assert "status:" in text
    assert "下一步" in text
    assert "From" in text
    assert "材料指针" in text
    assert "显式" in text
    assert "closed" in text


def test_cursor_rule_points_to_agents():
    text = (CURSOR / ".cursor" / "rules" / "agentic-swe.mdc").read_text(encoding="utf-8")
    assert "alwaysApply: true" in text
    assert "项目规则在 AGENTS.md 中。" in text
    assert "verify_fast" not in text
    assert len(text.splitlines()) <= 15


def test_agents_md_mentions_review():
    assert "`review`" in (CORE / "AGENTS.md").read_text(encoding="utf-8")


def test_hooks_use_isolated_python():
    settings = json.loads((CLAUDE / ".claude" / "settings.json").read_text(encoding="utf-8"))
    stop = settings["hooks"]["Stop"][0]["hooks"][0]["command"]
    assert "{{PYTHON}}" in stop
    assert "-I" in stop
    assert "-S" in stop
    assert "verify.py" in stop


def test_deny_covers_nested_secrets():
    settings = json.loads((CLAUDE / ".claude" / "settings.json").read_text(encoding="utf-8"))
    assert settings["$schema"] == "https://json.schemastore.org/claude-code-settings.json"
    deny = settings["permissions"]["deny"]
    for rule in [
        "Read(./.env)",
        "Read(./.env.*)",
        "Read(**/.env)",
        "Read(**/.env.*)",
        "Read(**/credentials*)",
        "Read(**/*.key)",
        "Read(**/id_rsa*)",
        "Read(**/*.p12)",
        "Read(**/*.pem)",
        "Read(**/.npmrc)",
    ]:
        assert rule in deny, rule
    assert not any(rule.startswith("Edit(") for rule in deny)
