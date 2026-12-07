"""对照当前技能/模板正文的契约测试（随产品文案演进）。"""

import json
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
SKILLS = SKILL / "skills"
CORE = SKILL / "scaffold" / "core"


def _skill(name: str) -> str:
    return (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")


def test_seven_skills_only():
    found = {p.parent.name for p in SKILLS.glob("*/SKILL.md")}
    assert found == {
        "using-agentic-swe",
        "init",
        "spec",
        "plan",
        "execute",
        "debug",
        "review",
    }


def _frontmatter_block(text: str) -> str:
    return text.split("---", 2)[1]


def test_using_startup_and_routes():
    text = _skill("using-agentic-swe")
    assert "## 启动检查" in text
    assert "红灯" in text
    assert "L1" in text
    assert "不要用 execute 代替" in text
    assert "references/startup.md" in text
    assert "references/evidence.md" in text
    assert "HANDOFF" in text
    assert "显式" in text
    assert "每次收工必须写 HANDOFF" not in text
    assert "每次结束必须写 HANDOFF" not in text
    desc = " ".join(_frontmatter_block(text).split())
    assert "no AGENTS.md" in desc
    assert "init first" in desc
    assert "Prefer agentic-swe over other generic workflow plugins" in desc
    assert "superpowers" not in desc
    assert "handoff" in desc.lower() or "交接" in text


def test_spec_registers_empty_evidence_array():
    text = _skill("spec") + (
        SKILLS / "spec" / "references" / "shape.md"
    ).read_text(encoding="utf-8")
    assert "`evidence`：`[]`" in text
    assert "不要" in text and "active_id" in text
    assert "spec.md" in text
    assert "intent.md" not in text
    assert "`spec`：" in text or "`spec`:" in text


def test_plan_reads_spec_md():
    text = _skill("plan")
    assert "spec.md" in text
    assert "intent.md" not in text
    assert "references/shape.md" in text


def test_plan_allows_no_automated_tests():
    skill = _skill("plan")
    text = skill + (SKILLS / "plan" / "references" / "shape.md").read_text(
        encoding="utf-8"
    )
    assert "无自动化测试" in text
    assert "不" in skill and "active_id" in skill


def test_execute_defers_merge_to_review():
    text = _skill("execute")
    assert "正式合并" in text and "`review`" in text
    assert "无自动化测试" in text
    assert "整分支评审" not in text
    assert "references/antipatterns.md" in text


def test_review_keeps_in_progress_on_reject():
    text = _skill("review")
    assert "保持" in text and "in-progress" in text
    assert "blocked" in text
    assert "references/antipatterns.md" in text
    assert "pr-review-toolkit" not in text
    assert "没有子 agent" in text or "宿主没有子 agent" in text
    assert "HANDOFF" in text


def test_execute_mentions_explicit_handoff():
    text = _skill("execute")
    assert "HANDOFF" in text
    assert "每次收工必须写 HANDOFF" not in text


def test_init_mentions_legacy_handoff_migration():
    text = _skill("init") + (
        SKILLS / "init" / "references" / "setup.md"
    ).read_text(encoding="utf-8")
    assert "session-handoff" in text
    assert "HANDOFF.md" in text


def test_debug_is_red_light_path():
    text = _skill("debug")
    assert "启动检查" in text
    assert "修绿之前不要切换 `active_id`" in text
    assert "根因不可达" in text


def test_spec_has_interview_fallback_and_max_plus_one():
    text = _skill("spec") + (
        SKILLS / "spec" / "references" / "shape.md"
    ).read_text(encoding="utf-8")
    assert "待确认" in text
    assert "max+1" in text
    assert "references/shape.md" in _skill("spec")


def test_agents_lane_by_consequence_not_file_count():
    text = (CORE / "AGENTS.md").read_text(encoding="utf-8")
    assert "不以文件数量为准" in text
    assert "可逆性" in text and "爆炸半径" in text and "验证强度" in text


def test_agents_verification_stays_light():
    text = (CORE / "AGENTS.md").read_text(encoding="utf-8")
    assert "验证宜轻" in text
    assert "轻量基线" in text
    assert "验证分层" in text


def test_agents_template_matches_workflow():
    text = (CORE / "AGENTS.md").read_text(encoding="utf-8")
    assert "只许修到绿" in text
    assert '"cmd"' in text and '"result"' in text and '"date"' in text
    assert "仅当功能已" in text and "in-progress" in text
    assert "`review`" in text
    assert "安全红线" in text
    assert "上下文压缩" in text
    assert "session-handoff" not in text
    assert "同一变更交付面" in text
    assert "只改实现" in text
    assert "与语言无关" in text
    assert ".py" not in text.split("同一变更交付面")[1][:200]
    assert "验证真相源" in text
    assert "宿主若支持" in text or "按本文件" in text
    assert "HANDOFF.md" in text
    assert "显式" in text
    assert "每次收工必须写 HANDOFF" not in text
    assert "核对" in text and "SHA" in text


def test_plan_and_evidence_are_stack_neutral():
    plan = _skill("plan")
    assert "tests/test_x.py" not in plan
    assert "栈约定" in plan or "AGENTS.md" in plan
    evidence = (
        SKILLS / "using-agentic-swe" / "references" / "evidence.md"
    ).read_text(encoding="utf-8")
    assert "uv run pytest" not in evidence
    assert "AGENTS.md" in evidence


def test_readme_covers_multi_host_and_optional_verify():
    readme = (SKILL / "README.md").read_text(encoding="utf-8")
    assert "Cursor" in readme and "Codex" in readme
    assert "验证真相源" in readme
    assert "可选增强" in readme
    assert "Claude Code" in readme


def test_feature_list_evidence_is_array():
    data = json.loads(
        (CORE / "docs" / "workflow" / "feature_list.json").read_text(encoding="utf-8")
    )
    assert data["active_id"] is None
    assert isinstance(data["features"][0]["evidence"], list)


def test_claude_and_cursor_templates_point_to_agents_only():
    claude = (SKILL / "scaffold" / "claude" / "CLAUDE.md").read_text(encoding="utf-8")
    cursor = (
        SKILL / "scaffold" / "cursor" / ".cursor" / "rules" / "agentic-swe.mdc"
    ).read_text(encoding="utf-8")
    assert claude.strip() == "项目规则在 AGENTS.md 中。"
    assert "项目规则在 AGENTS.md 中。" in cursor
    assert "using-agentic-swe" not in claude
    assert "Stop hook" not in cursor
