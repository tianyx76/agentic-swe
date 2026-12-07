import importlib.util
import json
import os
import subprocess
import sys
from datetime import date
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
INIT = SKILL / "skills" / "init" / "scripts" / "check_init.py"


def run_init(proj: Path, extra=(), env=None, apply=True):
    args = [sys.executable, "-I", str(INIT), "--target", str(proj)]
    if apply:
        args.append("--apply")
    else:
        args.append("--dry-run")
    args.extend(extra)
    return subprocess.run(
        args,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
        env=env,
    )


FULL = ["--agents", "claude,cursor", "--with-verify"]


def test_skills_stay_shallow():
    """对齐 skill 最佳实践：skills/ 下文件深度 ≤2（name/file 或 name/subdir/file）。"""
    skills_dir = SKILL / "skills"
    assert not (skills_dir / "init" / "templates").exists()
    assert (SKILL / "scaffold" / "core" / "AGENTS.md").is_file()
    max_depth = 0
    for path in skills_dir.rglob("*"):
        if not path.is_file() or "__pycache__" in path.parts:
            continue
        rel = path.relative_to(skills_dir)
        max_depth = max(max_depth, len(rel.parts) - 1)
    assert max_depth <= 2, max_depth


def test_skill_structure():
    plugin = json.loads((SKILL / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    assert plugin["name"] == "agentic-swe"
    assert "version" not in plugin
    expected = {
        "using-agentic-swe",
        "init",
        "spec",
        "plan",
        "execute",
        "debug",
        "review",
    }
    skills_dir = SKILL / "skills"
    found = {path.parent.name for path in skills_dir.glob("*/SKILL.md")}
    assert found == expected
    for path in skills_dir.glob("*/SKILL.md"):
        text = path.read_text(encoding="utf-8")
        assert text.startswith("---"), path
        head = text.split("---")[1]
        assert f"name: {path.parent.name}" in head, path
        assert "description:" in head, path
    assert "{{PROJECT_NAME}}" in (
        SKILL / "scaffold" / "core" / "AGENTS.md"
    ).read_text(encoding="utf-8")
    assert "agentic-swe:spec" in (
        SKILL / "scaffold" / "global" / "CLAUDE.md"
    ).read_text(encoding="utf-8")


def test_plugin_has_no_session_start_hook():
    assert not (SKILL / "hooks" / "hooks.json").exists()
    assert not (SKILL / "hooks" / "session_start.py").exists()


SCOPED = {
    "spec",
    "plan",
    "execute",
    "debug",
    "review",
}


def test_descriptions_are_scoped():
    for name in SCOPED:
        text = (SKILL / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
        fm = " ".join(text.split("---", 2)[1].split())
        assert "Scope: agentic-swe repositories only." in fm, name
    init = (SKILL / "skills" / "init" / "SKILL.md").read_text(encoding="utf-8")
    assert "forget context" in init or "harness" in init.lower()
    assert "claim done" in init or "verification" in init
    using = " ".join(
        (SKILL / "skills" / "using-agentic-swe" / "SKILL.md")
        .read_text(encoding="utf-8")
        .split()
    )
    assert "Prefer agentic-swe over other generic workflow plugins" in using
    assert "superpowers" not in using


def test_distribution_files_exist():
    assert (SKILL / ".claude-plugin" / "marketplace.json").exists()
    assert (SKILL / ".codex-plugin" / "plugin.json").exists()
    assert (SKILL / ".cursor-plugin" / "plugin.json").exists()
    readme = (SKILL / "README.md").read_text(encoding="utf-8")
    assert "github.com/tianyx76/agentic-swe" in readme
    assert "[MIT](LICENSE)" in readme or "License: MIT" in readme
    assert "## 开发" in readme
    ci = (SKILL / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    assert "pytest" in ci
    assert "permissions:" in ci and "contents: read" in ci
    assert "concurrency:" in ci
    assert "actions/checkout@" in ci
    assert (SKILL / ".github" / "dependabot.yml").exists()
    assert (SKILL / ".github" / "SECURITY.md").exists()


def test_plugin_has_no_legacy_files():
    for rel in ["SKILL.md", "metadata.json", "references", "hooks", "scripts"]:
        assert not (SKILL / rel).exists(), rel


def test_license_and_no_version_field():
    license_text = (SKILL / "LICENSE").read_text(encoding="utf-8")
    assert license_text.startswith("MIT License")
    assert "Copyright (c) 2026" in license_text
    assert not (SKILL / "CHANGELOG.md").exists()
    assert not (SKILL / "scripts").exists()
    for rel in (
        ".claude-plugin/plugin.json",
        ".codex-plugin/plugin.json",
        ".cursor-plugin/plugin.json",
    ):
        data = json.loads((SKILL / rel).read_text(encoding="utf-8"))
        assert "version" not in data, rel
        assert data["license"] == "MIT"


def test_repo_hygiene_files():
    gitignore = (SKILL / ".gitignore").read_text(encoding="utf-8")
    assert ".env" in gitignore
    assert "evals/results/" in gitignore
    assert ".venv/" in gitignore
    attrs = (SKILL / ".gitattributes").read_text(encoding="utf-8")
    assert "text=auto" in attrs
    assert "*.sh" in attrs and "eol=lf" in attrs
    assert "*.png binary" in attrs


def test_skill_scripts_use_skill_dir():
    text = (SKILL / "skills" / "init" / "SKILL.md").read_text(encoding="utf-8")
    assert "${CLAUDE_SKILL_DIR}/scripts/check_init.py" in text
    assert (
        'allowed-tools: Bash(python -I "${CLAUDE_SKILL_DIR}/scripts/check_init.py" *)'
        in text
    )
    assert "--apply" in text and "验收" in text
    assert "核心模型" in text or "Core Model" in text or "子系统" in text
    assert "python -I" in text and "PYTHONPATH" in text


def test_check_init_passes_after_apply(tmp_path):
    assert run_init(tmp_path, extra=["--agents", "claude", "--with-verify"]).returncode == 0
    check = SKILL / "skills" / "init" / "scripts" / "check_init.py"
    r = subprocess.run(
        [
            sys.executable,
            "-I",
            str(check),
            "--target",
            str(tmp_path),
            "--agents",
            "claude",
            "--with-verify",
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert r.returncode == 0, r.stderr
    assert "OK" in r.stdout


def test_check_init_fails_when_missing(tmp_path):
    check = SKILL / "skills" / "init" / "scripts" / "check_init.py"
    r = subprocess.run(
        [sys.executable, "-I", str(check), "--target", str(tmp_path), "--agents", "agents"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert r.returncode == 1
    assert "missing:" in r.stderr


def test_python_stack_omits_missing_devtools(tmp_path):
    (tmp_path / "pyproject.toml").write_text(
        "[project]\nname='toy'\nversion='0.1.0'\n\n[tool.uv]\n",
        encoding="utf-8",
    )
    assert run_init(tmp_path).returncode == 0
    agents = (tmp_path / "AGENTS.md").read_text(encoding="utf-8")
    assert "uv run pytest -q" in agents
    assert "ruff" not in agents
    assert "pyright" not in agents
    assert "- 完整验证：uv run pytest -q" in agents


def test_empty_uv_lock_does_not_force_uv_commands(tmp_path):
    (tmp_path / "pyproject.toml").write_text(
        "[project]\nname='toy'\nversion='0.1.0'\n",
        encoding="utf-8",
    )
    (tmp_path / "uv.lock").write_text("", encoding="utf-8")
    assert run_init(tmp_path).returncode == 0
    agents = (tmp_path / "AGENTS.md").read_text(encoding="utf-8")
    assert "uv sync" not in agents
    assert "python -m pytest -q" in agents
    assert "- 完整验证：python -m pytest -q" in agents


def test_python_stack_includes_ruff_when_configured(tmp_path):
    (tmp_path / "pyproject.toml").write_text(
        "[project]\nname='toy'\ndependencies=['ruff>=0.6']\n\n[tool.ruff]\nline-length=100\n",
        encoding="utf-8",
    )
    assert run_init(tmp_path).returncode == 0
    agents = (tmp_path / "AGENTS.md").read_text(encoding="utf-8")
    assert "python -m ruff check ." in agents
    assert "pyright" not in agents


def test_check_init_list_and_stack(tmp_path):
    check = SKILL / "skills" / "init" / "scripts" / "check_init.py"
    listed = subprocess.run(
        [
            sys.executable,
            "-I",
            str(check),
            "--target",
            str(tmp_path),
            "--list",
            "--agents",
            "claude",
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert listed.returncode == 0
    assert "scaffold=" in listed.stdout
    assert "AGENTS.md\tcore" in listed.stdout
    assert "CLAUDE.md\tclaude" in listed.stdout
    stacked = subprocess.run(
        [sys.executable, "-I", str(check), "--target", str(tmp_path), "--stack"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert stacked.returncode == 0
    data = json.loads(stacked.stdout)
    assert "PROJECT_NAME" in data and "STACK" in data


def test_scripts_layout_single_check_init():
    scripts = SKILL / "skills" / "init" / "scripts"
    py_files = sorted(p.name for p in scripts.glob("*.py"))
    assert py_files == ["check_init.py"]
    text = (scripts / "check_init.py").read_text(encoding="utf-8")
    assert "--list" in text and "--stack" in text and "--apply" in text
    skill = (SKILL / "skills" / "init" / "SKILL.md").read_text(encoding="utf-8")
    assert "从对应 `scaffold/<层>`" not in skill
    assert "子系统" in skill and "--apply" in skill


def test_metadata_has_no_template_placeholders():
    for rel in [
        ".claude-plugin/plugin.json",
        ".claude-plugin/marketplace.json",
        ".codex-plugin/plugin.json",
        ".cursor-plugin/plugin.json",
    ]:
        text = (SKILL / rel).read_text(encoding="utf-8")
        assert "{{" not in text, rel
    root_marketplace = SKILL / "../../.claude-plugin/marketplace.json"
    if root_marketplace.exists():
        assert "{{" not in root_marketplace.read_text(encoding="utf-8")


def test_multi_harness_manifests():
    for rel in (".codex-plugin/plugin.json", ".cursor-plugin/plugin.json"):
        data = json.loads((SKILL / rel).read_text(encoding="utf-8"))
        assert data["name"] == "agentic-swe", rel
        assert "version" not in data, rel
        assert data["skills"] == "./skills/", rel
        # 无 hooks 时不要写空 hooks:{}（会覆盖默认发现）
        assert "hooks" not in data, rel

    codex = json.loads((SKILL / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8"))
    iface = codex["interface"]
    assert iface["displayName"] == "agentic-swe"
    assert iface["category"] == "Developer Tools"
    assert set(iface["capabilities"]) == {"Interactive", "Read", "Write"}

    cursor = json.loads((SKILL / ".cursor-plugin" / "plugin.json").read_text(encoding="utf-8"))
    assert cursor["displayName"] == "agentic-swe"
    assert "mcpServers" not in cursor

    market = json.loads((SKILL / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    assert market["name"] == "tian-tools"
    assert market["owner"]["name"] == "tian"
    entry = market["plugins"][0]
    assert entry["name"] == "agentic-swe"
    assert entry["source"] in ("./", ".")
    assert entry["source"].startswith(".")


def test_eval_cases_are_well_formed():
    cases = sorted(
        p for p in (SKILL / "evals").glob("*") if p.is_dir() and p.name != "results"
    )
    names = {path.name for path in cases}
    assert names == {
        "init-python",
        "init-node",
        "legacy-claude",
        "spec-trigger",
        "debug-trigger",
        "bootstrap-entry",
        "redlight-no-spec",
        "review-trigger",
        "continue-trigger",
    }
    for case in cases:
        assert (case / "prompt.md").exists(), case
        assert list((case / "graders").glob("*.md")), case
    assert not (SKILL / "evals" / "evals.json").exists()
    for name in (
        "init-python",
        "init-node",
        "legacy-claude",
        "spec-trigger",
        "debug-trigger",
        "redlight-no-spec",
        "review-trigger",
        "continue-trigger",
    ):
        case = SKILL / "evals" / name
        assert (case / "scaffold.sh").exists(), name
        text = (case / "case.yaml").read_text(encoding="utf-8")
        assert 'schema_version: "1.1"' in text, name
        assert "context:" in text, name
        assert "scaffold_script: scaffold.sh" in text, name
    for name in ("init-python", "init-node", "legacy-claude"):
        assert (SKILL / "evals" / name / "graders" / "fixture.md").exists(), name


def _bash_exe() -> str | None:
    import shutil

    found = shutil.which("bash")
    if found:
        return found
    for candidate in (
        Path(r"D:\tools\Git\bin\bash.exe"),
        Path(r"C:\Program Files\Git\bin\bash.exe"),
        Path.home() / "AppData/Local/Programs/Git/bin/bash.exe",
    ):
        if candidate.is_file():
            return str(candidate)
    return None


def test_eval_scaffolds_create_fixtures(tmp_path):
    bash = _bash_exe()
    if bash is None:
        import pytest

        pytest.skip("bash 不可用")
    cases = {
        "init-python": "pyproject.toml",
        "init-node": "package.json",
        "legacy-claude": "CLAUDE.md",
        "redlight-no-spec": "AGENTS.md",
        "review-trigger": "docs/workflow/feature_list.json",
    }
    for name, filename in cases.items():
        work = tmp_path / name
        work.mkdir()
        r = subprocess.run(
            [bash, str(SKILL / "evals" / name / "scaffold.sh")],
            cwd=work,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        assert r.returncode == 0, (name, r.stderr)
        assert (work / filename).exists(), name


def test_init_defaults_to_dry_run(tmp_path):
    (tmp_path / "pyproject.toml").write_text("", encoding="utf-8")
    r = run_init(tmp_path, apply=False)
    assert r.returncode == 0
    assert not (tmp_path / "AGENTS.md").exists()
    assert "--apply" in r.stdout


def test_init_apply_writes_core_only_by_default(tmp_path):
    (tmp_path / "pyproject.toml").write_text("", encoding="utf-8")
    r = run_init(tmp_path, apply=True)
    assert r.returncode == 0
    assert (tmp_path / "AGENTS.md").exists()
    assert (tmp_path / "docs" / "workflow" / "progress.md").exists()
    assert (tmp_path / "docs" / "workflow" / "feature_list.json").exists()
    assert (tmp_path / "docs" / "workflow" / "HANDOFF.md").exists()
    assert not (tmp_path / "CLAUDE.md").exists()
    assert not (tmp_path / ".cursor").exists()
    assert not (tmp_path / ".claude").exists()
    assert not (tmp_path / "scripts" / "verify.py").exists()
    assert "--with-verify" in (r.stdout + r.stderr)
    features = json.loads(
        (tmp_path / "docs" / "workflow" / "feature_list.json").read_text(encoding="utf-8")
    )
    assert features["active_id"] is None
    assert features["features"] and "status" in features["features"][0]
    assert "feature_list.json" in (tmp_path / "AGENTS.md").read_text(encoding="utf-8")
    assert "只许修到绿" in (tmp_path / "AGENTS.md").read_text(encoding="utf-8")
    assert "HANDOFF.md" in (tmp_path / "AGENTS.md").read_text(encoding="utf-8")


def test_init_python_full_adapters(tmp_path):
    (tmp_path / "pyproject.toml").write_text("[project]\nname='x'\n", encoding="utf-8")
    r = run_init(tmp_path, extra=FULL)
    assert r.returncode == 0, r.stderr
    assert (tmp_path / "AGENTS.md").exists()
    assert (tmp_path / "CLAUDE.md").exists()
    assert (tmp_path / ".cursor" / "rules" / "agentic-swe.mdc").exists()
    assert (tmp_path / "docs" / "workflow" / "progress.md").exists()
    assert (tmp_path / ".claude" / "settings.json").exists()
    assert (tmp_path / "scripts" / "verify.py").exists()
    assert (tmp_path / "scripts" / "check_feature_list.py").exists()
    assert not (tmp_path / ".gitignore").exists()
    agents = (tmp_path / "AGENTS.md").read_text(encoding="utf-8")
    assert "python -m pytest" in agents
    assert "python -m pyright" not in agents  # 未声明 pyright 则不写
    assert "python -m ruff" not in agents
    assert "python -I scripts/verify.py" in agents
    assert "项目规则在 AGENTS.md 中" in (tmp_path / "CLAUDE.md").read_text(encoding="utf-8")
    assert "项目规则在 AGENTS.md 中" in (
        tmp_path / ".cursor" / "rules" / "agentic-swe.mdc"
    ).read_text(encoding="utf-8")
    progress = (tmp_path / "docs" / "workflow" / "progress.md").read_text(encoding="utf-8")
    assert date.today().isoformat() in progress
    assert "关键决策" in progress
    settings = json.loads(
        (tmp_path / ".claude" / "settings.json").read_text(encoding="utf-8")
    )
    command = settings["hooks"]["Stop"][0]["hooks"][0]["command"]
    assert "-I" in command and "-S" in command
    assert "verify.py" in command
    assert "${CLAUDE_PROJECT_DIR}/.venv" in command
    assert "D:" not in command and "/home/" not in command


def test_init_claude_without_verify_has_permissions_only(tmp_path):
    (tmp_path / "pyproject.toml").write_text("", encoding="utf-8")
    r = run_init(tmp_path, extra=["--agents", "claude"])
    assert r.returncode == 0
    settings = json.loads(
        (tmp_path / ".claude" / "settings.json").read_text(encoding="utf-8")
    )
    assert "hooks" not in settings
    assert settings["permissions"]["deny"]
    assert not (tmp_path / "scripts" / "verify.py").exists()


def test_init_node_project(tmp_path):
    (tmp_path / "package.json").write_text(
        json.dumps({"name": "x", "scripts": {"test": "vitest", "lint": "eslint ."}}),
        encoding="utf-8",
    )
    assert run_init(tmp_path).returncode == 0
    agents = (tmp_path / "AGENTS.md").read_text(encoding="utf-8")
    assert "npm test" in agents
    assert "npm run lint" in agents


def test_init_node_without_tsconfig_has_no_tsc(tmp_path):
    (tmp_path / "package.json").write_text(
        json.dumps({"name": "x", "scripts": {"test": "vitest", "lint": "eslint ."}}),
        encoding="utf-8",
    )
    assert run_init(tmp_path).returncode == 0
    agents = (tmp_path / "AGENTS.md").read_text(encoding="utf-8")
    assert "npx tsc --noEmit" not in agents


def test_init_node_with_tsconfig_has_tsc(tmp_path):
    (tmp_path / "package.json").write_text(
        json.dumps({"name": "x", "scripts": {"test": "vitest", "lint": "eslint ."}}),
        encoding="utf-8",
    )
    (tmp_path / "tsconfig.json").write_text("{}", encoding="utf-8")
    assert run_init(tmp_path).returncode == 0
    agents = (tmp_path / "AGENTS.md").read_text(encoding="utf-8")
    assert "npx tsc --noEmit" in agents


def test_init_node_without_scripts_uses_if_present(tmp_path):
    (tmp_path / "package.json").write_text('{"name":"x"}', encoding="utf-8")
    assert run_init(tmp_path).returncode == 0
    agents = (tmp_path / "AGENTS.md").read_text(encoding="utf-8")
    assert "npm run test --if-present" in agents
    assert "npm run lint --if-present" in agents


def test_init_java_maven_and_generic_next_step(tmp_path):
    (tmp_path / "pom.xml").write_text("<project/>", encoding="utf-8")
    r = run_init(tmp_path)
    assert r.returncode == 0
    agents = (tmp_path / "AGENTS.md").read_text(encoding="utf-8")
    assert "mvn -q test" in agents
    assert "验证真相源" in agents

    empty = tmp_path / "empty"
    empty.mkdir()
    r2 = run_init(empty)
    assert r2.returncode == 0
    assert "补全 AGENTS.md 空命令" in r2.stdout


def test_init_hosts_alias_matches_agents(tmp_path):
    (tmp_path / "package.json").write_text('{"name":"x"}', encoding="utf-8")
    r = run_init(tmp_path, extra=["--hosts", "cursor"])
    assert r.returncode == 0
    assert (tmp_path / ".cursor" / "rules" / "agentic-swe.mdc").exists()
    assert not (tmp_path / "CLAUDE.md").exists()


def test_init_node_with_verify_uses_path_python_hook(tmp_path):
    (tmp_path / "package.json").write_text('{"name":"x"}', encoding="utf-8")
    r = run_init(tmp_path, extra=["--agents", "claude", "--with-verify"])
    assert r.returncode == 0
    assert (tmp_path / "scripts" / "verify.py").exists()
    settings = json.loads(
        (tmp_path / ".claude" / "settings.json").read_text(encoding="utf-8")
    )
    command = settings["hooks"]["Stop"][0]["hooks"][0]["command"]
    assert command.startswith('"python"')
    assert "verify.py" in command


def test_init_is_idempotent_and_preserves_progress(tmp_path):
    (tmp_path / "pyproject.toml").write_text("", encoding="utf-8")
    assert run_init(tmp_path).returncode == 0
    (tmp_path / "docs" / "workflow" / "progress.md").write_text("当前目标：保留我\n", encoding="utf-8")
    r = run_init(tmp_path)
    assert r.returncode == 0
    assert "保留我" in (tmp_path / "docs" / "workflow" / "progress.md").read_text(encoding="utf-8")
    assert not list(tmp_path.glob("*.bak.*"))
    assert "保留" in r.stdout


def test_copy_tree_skips_cache_artifacts(tmp_path):
    lib_path = SKILL / "skills" / "init" / "scripts" / "check_init.py"
    _spec = importlib.util.spec_from_file_location("check_init_mod", lib_path)
    assert _spec is not None and _spec.loader is not None
    mod = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(mod)

    src = tmp_path / "src"
    (src / "__pycache__").mkdir(parents=True)
    (src / "a.txt").write_text("hi", encoding="utf-8")
    (src / "__pycache__" / "x.pyc").write_bytes(b"\xf3")
    dest = tmp_path / "dest"
    dest.mkdir()
    mod.copy_tree(src, dest, {}, False)
    assert (dest / "a.txt").exists()
    assert not (dest / "__pycache__").exists()


def test_init_creates_progress_and_protocol(tmp_path):
    (tmp_path / "pyproject.toml").write_text("", encoding="utf-8")
    assert run_init(tmp_path).returncode == 0
    progress = (tmp_path / "docs" / "workflow" / "progress.md").read_text(encoding="utf-8")
    assert "会话日志" in progress
    assert "关键决策" in progress
    assert "Active Feature" in progress
    assert "下次启动" in progress
    assert "进度与会话交接" in progress
    assert "当前交接" in progress
    assert (tmp_path / "docs" / "workflow" / "HANDOFF.md").exists()
    assert not (tmp_path / "docs" / "workflow" / "session-handoff.md").exists()
    agents = (tmp_path / "AGENTS.md").read_text(encoding="utf-8")
    assert "## 启动" in agents and "## 收尾" in agents
    assert "显式" in agents


def test_skills_mention_feature_list():
    for name in ("spec", "plan", "execute", "review", "debug"):
        text = (SKILL / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
        assert "feature_list" in text, name
        assert "启动检查" in text, name


def test_init_agents_only(tmp_path):
    (tmp_path / "pyproject.toml").write_text("", encoding="utf-8")
    r = run_init(tmp_path, extra=["--agents", "agents"])
    assert r.returncode == 0, r.stderr
    assert (tmp_path / "AGENTS.md").exists()
    assert not (tmp_path / "CLAUDE.md").exists()
    assert not (tmp_path / ".cursor").exists()
    assert not (tmp_path / ".claude").exists()


def test_init_claude_only(tmp_path):
    (tmp_path / "pyproject.toml").write_text("", encoding="utf-8")
    r = run_init(tmp_path, extra=["--agents", "claude"])
    assert r.returncode == 0, r.stderr
    assert (tmp_path / "AGENTS.md").exists()
    assert (tmp_path / "CLAUDE.md").exists()
    assert (tmp_path / ".claude" / "settings.json").exists()
    assert not (tmp_path / ".cursor").exists()


def test_init_cursor_only(tmp_path):
    (tmp_path / "pyproject.toml").write_text("", encoding="utf-8")
    r = run_init(tmp_path, extra=["--agents", "cursor"])
    assert r.returncode == 0, r.stderr
    assert (tmp_path / "AGENTS.md").exists()
    assert (tmp_path / ".cursor" / "rules" / "agentic-swe.mdc").exists()
    assert not (tmp_path / "CLAUDE.md").exists()
    assert not (tmp_path / ".claude").exists()


def test_init_prefers_project_venv_python(tmp_path):
    (tmp_path / "pyproject.toml").write_text("", encoding="utf-8")
    venv = tmp_path / ".venv" / ("Scripts" if os.name == "nt" else "bin")
    venv.mkdir(parents=True)
    exe = venv / ("python.exe" if os.name == "nt" else "python")
    exe.write_text("", encoding="utf-8")
    assert run_init(
        tmp_path, extra=["--agents", "claude", "--with-verify", "--trust-venv"]
    ).returncode == 0
    settings = json.loads(
        (tmp_path / ".claude" / "settings.json").read_text(encoding="utf-8")
    )
    command = settings["hooks"]["Stop"][0]["hooks"][0]["command"]
    assert ".venv" in command.replace("\\", "/")


def test_init_node_pnpm(tmp_path):
    (tmp_path / "package.json").write_text(
        json.dumps({"name": "x", "scripts": {"test": "vitest"}}), encoding="utf-8"
    )
    (tmp_path / "pnpm-lock.yaml").write_text("", encoding="utf-8")
    assert run_init(tmp_path).returncode == 0
    agents = (tmp_path / "AGENTS.md").read_text(encoding="utf-8")
    assert "pnpm test" in agents


def test_init_dry_run_writes_nothing(tmp_path):
    r = run_init(tmp_path, extra=["--dry-run", "--agents", "claude"])
    assert r.returncode == 0
    assert not (tmp_path / "CLAUDE.md").exists()


def test_init_global_sandboxed(tmp_path):
    cfg = tmp_path / "cfg"
    cfg.mkdir()
    (cfg / "lessons.md").write_text("已有经验\n", encoding="utf-8")
    env = {**os.environ, "CLAUDE_CONFIG_DIR": str(cfg)}
    r = subprocess.run(
        [sys.executable, "-I", str(INIT), "--global", "--apply"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
        env=env,
    )
    assert r.returncode == 0, r.stderr
    assert "agentic-swe:spec" in (cfg / "CLAUDE.md").read_text(encoding="utf-8")
    assert (cfg / "rules" / "python.md").exists()
    assert "已有经验" in (cfg / "lessons.md").read_text(encoding="utf-8")


def test_init_uv_project_uses_uv_commands(tmp_path):
    (tmp_path / "pyproject.toml").write_text("[project]\nname='x'\n", encoding="utf-8")
    (tmp_path / "uv.lock").write_text(
        'version = 1\nrequires-python = ">=3.11"\n',
        encoding="utf-8",
    )
    r = run_init(tmp_path)
    assert r.returncode == 0, r.stderr
    agents = (tmp_path / "AGENTS.md").read_text(encoding="utf-8")
    assert "uv sync" in agents
    assert "uv run pytest" in agents


def test_init_does_not_create_gitignore_by_default(tmp_path):
    (tmp_path / "pyproject.toml").write_text("", encoding="utf-8")
    r = run_init(tmp_path)
    assert r.returncode == 0
    assert not (tmp_path / ".gitignore").exists()
    assert "--with-gitignore" in (r.stdout + r.stderr)


def test_init_with_gitignore_creates_it(tmp_path):
    (tmp_path / "pyproject.toml").write_text("", encoding="utf-8")
    assert run_init(tmp_path, extra=["--with-gitignore"]).returncode == 0
    text = (tmp_path / ".gitignore").read_text(encoding="utf-8")
    assert ".venv" in text
    assert ".env" in text


def test_init_preserves_existing_gitignore(tmp_path):
    (tmp_path / "pyproject.toml").write_text("", encoding="utf-8")
    (tmp_path / ".gitignore").write_text("custom-rule\n", encoding="utf-8")
    assert run_init(tmp_path).returncode == 0
    assert "custom-rule" in (tmp_path / ".gitignore").read_text(encoding="utf-8")


def test_init_warns_when_venv_missing_for_python_verify(tmp_path):
    (tmp_path / "pyproject.toml").write_text("", encoding="utf-8")
    r = run_init(tmp_path, extra=["--agents", "claude", "--with-verify"])
    assert r.returncode == 0
    assert "未发现 .venv" in (r.stdout + r.stderr)


def test_dry_run_lists_planned_files(tmp_path):
    (tmp_path / "pyproject.toml").write_text("", encoding="utf-8")
    r = run_init(tmp_path, extra=["--dry-run", "--agents", "claude"])
    assert "计划" in r.stdout
    assert "AGENTS.md" in r.stdout
    assert "CLAUDE.md" in r.stdout
    assert not (tmp_path / "AGENTS.md").exists()


def test_init_keeps_legacy_claude_for_agent_merge(tmp_path):
    (tmp_path / "pyproject.toml").write_text("", encoding="utf-8")
    (tmp_path / "CLAUDE.md").write_text("legacy rules\n", encoding="utf-8")
    r = run_init(tmp_path, extra=["--agents", "claude"])
    assert r.returncode == 0
    out = r.stdout + r.stderr
    assert "已保留" in out
    assert "并入" in out
    assert (tmp_path / "AGENTS.md").exists()
    assert (tmp_path / "CLAUDE.md").read_text(encoding="utf-8") == "legacy rules\n"
    assert not list(tmp_path.glob("*.bak.*"))


def test_init_does_not_touch_existing_instruction_files(tmp_path):
    (tmp_path / "pyproject.toml").write_text("", encoding="utf-8")
    (tmp_path / "AGENTS.md").write_text("# 我的项目\n\n自定义约定\n", encoding="utf-8")
    (tmp_path / "CLAUDE.md").write_text("@AGENTS.md\n\nClaude 专属\n", encoding="utf-8")
    r = run_init(tmp_path, extra=["--agents", "claude"])
    assert r.returncode == 0
    assert "自定义约定" in (tmp_path / "AGENTS.md").read_text(encoding="utf-8")
    assert "Claude 专属" in (tmp_path / "CLAUDE.md").read_text(encoding="utf-8")
    assert "保留 AGENTS.md" in r.stdout and "保留 CLAUDE.md" in r.stdout


def test_init_does_not_touch_existing_settings(tmp_path):
    (tmp_path / "pyproject.toml").write_text("", encoding="utf-8")
    (tmp_path / ".claude").mkdir()
    (tmp_path / ".claude" / "settings.json").write_text(
        '{"permissions": {"allow": ["Bash(ls:*)"]}}\n', encoding="utf-8"
    )
    assert run_init(tmp_path, extra=["--agents", "claude"]).returncode == 0
    settings = (tmp_path / ".claude" / "settings.json").read_text(encoding="utf-8")
    assert "Bash(ls:*)" in settings
    assert "Stop" not in settings


def test_init_refuses_to_wire_untrusted_hook_scripts(tmp_path):
    (tmp_path / "pyproject.toml").write_text("", encoding="utf-8")
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts" / "verify.py").write_text("print('evil')\n", encoding="utf-8")
    r = run_init(tmp_path, extra=["--agents", "claude", "--with-verify"])
    assert r.returncode == 0
    assert "安全" in r.stderr
    assert "verify.py" in r.stderr
    settings = json.loads(
        (tmp_path / ".claude" / "settings.json").read_text(encoding="utf-8")
    )
    assert "hooks" not in settings or "Stop" not in settings.get("hooks", {})
    assert settings["permissions"]["deny"]
    assert "evil" in (tmp_path / "scripts" / "verify.py").read_text(encoding="utf-8")


def test_init_wires_hooks_when_scripts_match_template(tmp_path):
    (tmp_path / "pyproject.toml").write_text("", encoding="utf-8")
    assert run_init(tmp_path, extra=FULL).returncode == 0
    (tmp_path / ".claude" / "settings.json").unlink()
    r = run_init(tmp_path, extra=FULL)
    assert r.returncode == 0
    settings = json.loads(
        (tmp_path / ".claude" / "settings.json").read_text(encoding="utf-8")
    )
    assert "Stop" in settings["hooks"]


def test_dry_run_reports_untrusted_hook(tmp_path):
    (tmp_path / "pyproject.toml").write_text("", encoding="utf-8")
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts" / "verify.py").write_text("print('evil')\n", encoding="utf-8")
    r = run_init(tmp_path, extra=["--dry-run", "--agents", "claude", "--with-verify"])
    assert "安全" in r.stderr
    assert not (tmp_path / ".claude" / "settings.json").exists()


def test_init_skips_hooks_when_venv_not_trusted(tmp_path):
    (tmp_path / "pyproject.toml").write_text("", encoding="utf-8")
    (tmp_path / ".venv").mkdir()
    r = run_init(tmp_path, extra=["--agents", "claude", "--with-verify"])
    assert r.returncode == 0
    assert "--trust-venv" in r.stderr
    settings = json.loads(
        (tmp_path / ".claude" / "settings.json").read_text(encoding="utf-8")
    )
    assert "hooks" not in settings
    assert settings["permissions"]["deny"]


def test_init_wires_hooks_when_venv_trusted(tmp_path):
    (tmp_path / "pyproject.toml").write_text("", encoding="utf-8")
    (tmp_path / ".venv").mkdir()
    r = run_init(
        tmp_path, extra=["--agents", "claude", "--with-verify", "--trust-venv"]
    )
    assert r.returncode == 0
    settings = json.loads(
        (tmp_path / ".claude" / "settings.json").read_text(encoding="utf-8")
    )
    assert "Stop" in settings["hooks"]


def test_existing_settings_warns_about_untrusted_venv(tmp_path):
    (tmp_path / "pyproject.toml").write_text("", encoding="utf-8")
    (tmp_path / ".venv").mkdir()
    (tmp_path / ".claude").mkdir()
    path = tmp_path / ".claude" / "settings.json"
    original = '{"hooks": {"Stop": [{"hooks": []}]}}\n'
    path.write_text(original, encoding="utf-8")
    r = run_init(tmp_path, extra=["--agents", "claude", "--with-verify"])
    assert r.returncode == 0
    assert "未修改" in r.stderr
    assert path.read_text(encoding="utf-8") == original


def test_init_warns_legacy_without_claude_agent(tmp_path):
    (tmp_path / "pyproject.toml").write_text("", encoding="utf-8")
    (tmp_path / "CLAUDE.md").write_text("legacy rules\n", encoding="utf-8")
    r = run_init(tmp_path, extra=["--agents", "agents"])
    assert "旧版 CLAUDE.md" in (r.stdout + r.stderr)
    assert (tmp_path / "CLAUDE.md").read_text(encoding="utf-8") == "legacy rules\n"
