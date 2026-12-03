"""agentic-swe init 唯一脚本：计划 / 占位符 / 创建 / 验收。

日常：`--list` / `--stack` → 用户确认 → `--apply` 只建缺失 → 无旗标验收。
脚手架在插件根 `scaffold/`。
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import date
from pathlib import Path

# skills/init/scripts/check_init.py → 插件根
PLUGIN_ROOT = Path(__file__).resolve().parents[3]
SCAFFOLD = PLUGIN_ROOT / "scaffold"
CORE_TEMPLATE = SCAFFOLD / "core"
CLAUDE_TEMPLATE = SCAFFOLD / "claude"
CURSOR_TEMPLATE = SCAFFOLD / "cursor"
VERIFY_TEMPLATE = SCAFFOLD / "verify"
GLOBAL_TEMPLATE = SCAFFOLD / "global"
EXECUTABLES = {"verify.py"}
HOOK_TARGETS = {"verify.py": "scripts/verify.py"}
IGNORED_DIRS = {"__pycache__", ".pytest_cache"}


def _read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        return ""


def re_search_dep(text: str, name: str) -> bool:
    """在清单文本里找依赖包名。"""
    return (
        re.search(
            rf"(?i)(^|[\s\"'\[\],=]){re.escape(name)}([\s\"'\[\],=<>=~!0-9]|$)",
            text,
        )
        is not None
    )


def python_has_ruff(target: Path) -> bool:
    """项目是否声明/配置了 ruff（未声明则不写入不可跑的命令）。"""
    if (target / "ruff.toml").exists() or (target / ".ruff.toml").exists():
        return True
    pyproject = _read_text(target / "pyproject.toml")
    if "[tool.ruff" in pyproject or re_search_dep(pyproject, "ruff"):
        return True
    return any(re_search_dep(_read_text(req), "ruff") for req in target.glob("requirements*.txt"))


def python_has_pyright(target: Path) -> bool:
    """项目是否声明/配置了 pyright / basedpyright。"""
    if (target / "pyrightconfig.json").exists():
        return True
    pyproject = _read_text(target / "pyproject.toml")
    if "[tool.pyright" in pyproject or "[tool.basedpyright" in pyproject:
        return True
    for name in ("pyright", "basedpyright"):
        if re_search_dep(pyproject, name):
            return True
        if any(re_search_dep(_read_text(req), name) for req in target.glob("requirements*.txt")):
            return True
    return False

def uv_lock_is_usable(path: Path) -> bool:
    """uv.lock 存在且可解析（至少含 version）；空文件/乱码不算 uv 项目。"""
    if not path.is_file():
        return False
    raw = _read_text(path).lstrip("\ufeff").strip()
    if not raw:
        return False
    import tomllib

    try:
        data = tomllib.loads(raw)
    except tomllib.TOMLDecodeError:
        return False
    return isinstance(data, dict) and "version" in data

def uses_uv_project(target: Path) -> bool:
    """是否按 uv 工作流写命令：有效 uv.lock，或 pyproject 含 [tool.uv]。"""
    if uv_lock_is_usable(target / "uv.lock"):
        return True
    return "[tool.uv]" in _read_text(target / "pyproject.toml")


def detect_stack(target: Path) -> dict[str, str]:
    """按项目清单文件判断技术栈与常用命令。"""
    python_markers = ("pyproject.toml", "requirements.txt", "setup.py", "setup.cfg")
    if any((target / name).exists() for name in python_markers):
        pyproject = target / "pyproject.toml"
        uses_uv = uses_uv_project(target)
        has_ruff = python_has_ruff(target)
        has_pyright = python_has_pyright(target)
        if uses_uv:
            return {
                "name": "python-uv",
                "install": "uv sync",
                "test": "uv run pytest -q",
                "lint": "uv run ruff check ." if has_ruff else "",
                "type": "uv run pyright" if has_pyright else "",
            }
        if pyproject.exists():
            install = "pip install -e ."
        else:
            install = "pip install -r requirements.txt"
        return {
            "name": "python",
            "install": install,
            "test": "python -m pytest -q",
            "lint": "python -m ruff check ." if has_ruff else "",
            "type": "python -m pyright" if has_pyright else "",
        }
    if (target / "package.json").exists():
        pm = "npm"
        if (target / "bun.lockb").exists() or (target / "bun.lock").exists():
            pm = "bun"
        elif (target / "pnpm-lock.yaml").exists():
            pm = "pnpm"
        elif (target / "yarn.lock").exists():
            pm = "yarn"
        scripts: dict[str, str] = {}
        try:
            data = json.loads((target / "package.json").read_text(encoding="utf-8"))
            if isinstance(data, dict) and isinstance(data.get("scripts"), dict):
                scripts = {str(key): str(value) for key, value in data["scripts"].items()}
        except (OSError, json.JSONDecodeError):
            scripts = {}
        test = "npm test" if pm == "npm" else f"{pm} test"
        lint = "npm run lint" if pm == "npm" else f"{pm} run lint"
        if "test" not in scripts:
            test = f"{pm} run test --if-present"
        if "lint" not in scripts:
            lint = f"{pm} run lint --if-present"
        has_tsconfig = (target / "tsconfig.json").exists()
        typecheck = ""
        if has_tsconfig:
            typecheck = (
                "npx tsc --noEmit" if pm == "npm" else f"{pm} exec tsc --noEmit"
            )
        return {
            "name": f"node-{pm}",
            "install": f"{pm} install",
            "test": test,
            "lint": lint,
            "type": typecheck,
        }
    if (target / "go.mod").exists():
        return {
            "name": "go",
            "install": "go mod download",
            "test": "go test ./...",
            "lint": "go vet ./...",
            "type": "",
        }
    if (target / "Cargo.toml").exists():
        return {
            "name": "rust",
            "install": "cargo fetch",
            "test": "cargo test",
            "lint": "cargo clippy -- -D warnings",
            "type": "",
        }
    if (target / "pom.xml").exists() or (target / "build.gradle").exists() or (
        target / "build.gradle.kts"
    ).exists():
        if (target / "pom.xml").exists():
            return {
                "name": "java-maven",
                "install": "mvn -q -DskipTests dependency:resolve",
                "test": "mvn -q test",
                "lint": "",
                "type": "",
            }
        return {
            "name": "java-gradle",
            "install": "./gradlew dependencies --quiet",
            "test": "./gradlew test",
            "lint": "",
            "type": "",
        }
    if (target / "composer.json").exists():
        return {
            "name": "php-composer",
            "install": "composer install",
            "test": "composer test",
            "lint": "",
            "type": "",
        }
    if (target / "Gemfile").exists():
        return {
            "name": "ruby-bundler",
            "install": "bundle install",
            "test": "bundle exec rake test",
            "lint": "",
            "type": "",
        }
    if any(target.glob("*.csproj")) or any(target.glob("*.sln")):
        return {
            "name": "dotnet",
            "install": "dotnet restore",
            "test": "dotnet test",
            "lint": "",
            "type": "",
        }
    # generic：命令留空，须在 AGENTS.md 手工补全（验证真相源仍是 AGENTS）
    return {"name": "generic", "install": "", "test": "", "lint": "", "type": ""}


def render(text: str, values: dict[str, str]) -> str:
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", value)
    return text


def parse_agents(raw: str) -> set[str]:
    """解析 --agents；agents/codex 只生成核心；all = claude+cursor。"""
    values = {item.strip().lower() for item in raw.split(",") if item.strip()}
    if "all" in values:
        values = {"claude", "cursor"}
    values.discard("agents")
    values.discard("codex")
    unknown = values - {"claude", "cursor"}
    if unknown:
        raise SystemExit(f"unknown --agents value: {', '.join(sorted(unknown))}")
    return values


def iter_layer_relpaths(source: Path, *, with_gitignore: bool) -> list[str]:
    """列出某一脚手架层将落盘的相对路径。"""
    out: list[str] = []
    if not source.is_dir():
        return out
    for src in sorted(source.rglob("*")):
        if not src.is_file():
            continue
        rel = src.relative_to(source)
        if (
            any(part in IGNORED_DIRS for part in rel.parts)
            or src.suffix == ".pyc"
            or ".bak." in src.name
            or (rel.name == ".gitignore" and not with_gitignore)
        ):
            continue
        out.append(rel.as_posix())
    return out


def expected_project_relpaths(
    agents: set[str],
    *,
    with_verify: bool,
    with_gitignore: bool,
) -> list[str]:
    """按选项汇总项目级应存在的相对路径（去重保序）。"""
    layers = [CORE_TEMPLATE]
    if "claude" in agents:
        layers.append(CLAUDE_TEMPLATE)
    if "cursor" in agents:
        layers.append(CURSOR_TEMPLATE)
    if with_verify:
        layers.append(VERIFY_TEMPLATE)
    seen: set[str] = set()
    ordered: list[str] = []
    for layer in layers:
        for rel in iter_layer_relpaths(layer, with_gitignore=with_gitignore):
            if rel not in seen:
                seen.add(rel)
                ordered.append(rel)
    return ordered


def expected_global_relpaths() -> list[str]:
    """全局层应存在的相对路径（相对 CLAUDE_CONFIG_DIR）。"""
    return iter_layer_relpaths(GLOBAL_TEMPLATE, with_gitignore=True)


def validate_feature_list_file(path: Path) -> list[str]:
    """校验 feature_list.json；返回错误文案列表。"""
    checker = VERIFY_TEMPLATE / "scripts" / "check_feature_list.py"
    if not checker.is_file():
        return [f"missing checker template: {checker}"]
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"feature_list.json: {exc}"]
    spec = importlib_util_spec(checker)
    mod = load_module(spec, "check_feature_list")
    errs = mod.validate_feature_list(data)
    return [f"feature_list.json: {e}" for e in errs]


def importlib_util_spec(path: Path):
    import importlib.util

    spec = importlib.util.spec_from_file_location(path.stem, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    return spec


def load_module(spec, name: str):
    import importlib.util

    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def check_project(
    target: Path,
    agents: set[str],
    *,
    with_verify: bool,
    with_gitignore: bool,
) -> list[str]:
    """验收项目 init 结果；空列表表示通过。"""
    errors: list[str] = []
    for rel in expected_project_relpaths(
        agents, with_verify=with_verify, with_gitignore=with_gitignore
    ):
        if not (target / rel).is_file():
            errors.append(f"missing: {rel}")
    agents_md = target / "AGENTS.md"
    if agents_md.is_file():
        text = agents_md.read_text(encoding="utf-8")
        if "{{" in text:
            errors.append("AGENTS.md: 仍有未替换占位符 {{…}}")
    fl = target / "docs" / "workflow" / "feature_list.json"
    if fl.is_file():
        errors.extend(validate_feature_list_file(fl))
    if "claude" in agents:
        claude = target / "CLAUDE.md"
        if claude.is_file():
            first = claude.read_text(encoding="utf-8").lstrip().splitlines()[:1]
            if not first or not first[0].startswith("@AGENTS.md"):
                errors.append("CLAUDE.md: 首行须为 @AGENTS.md")
        settings = target / ".claude" / "settings.json"
        if settings.is_file():
            try:
                json.loads(settings.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                errors.append(f".claude/settings.json: {exc}")
    return errors


def check_global(config: Path) -> list[str]:
    """验收全局层；空列表表示通过。"""
    errors: list[str] = []
    for rel in expected_global_relpaths():
        if not (config / rel).is_file():
            errors.append(f"missing: {rel}")
    return errors


def merge_actions(
    *parts: dict[str, list[str]],
) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {"wrote": [], "kept": []}
    for part in parts:
        out["wrote"].extend(part["wrote"])
        out["kept"].extend(part["kept"])
    return out


def copy_tree(
    source: Path,
    target: Path,
    values: dict[str, str],
    dry_run: bool,
    with_gitignore: bool = False,
) -> dict[str, list[str]]:
    """把某一层模板复制到目标项目（相对路径保持不变）。"""
    actions: dict[str, list[str]] = {"wrote": [], "kept": []}
    if not source.is_dir():
        return actions
    for src in sorted(source.rglob("*")):
        if not src.is_file():
            continue
        rel = src.relative_to(source)
        rel_posix = rel.as_posix()
        if (
            any(part in IGNORED_DIRS for part in rel.parts)
            or src.suffix == ".pyc"
            or ".bak." in src.name
            or (rel.name == ".gitignore" and not with_gitignore)
        ):
            continue
        dest = target / rel
        if dest.exists():
            actions["kept"].append(rel_posix)
            continue
        if dry_run:
            actions["wrote"].append(rel_posix)
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(render(src.read_text(encoding="utf-8"), values), encoding="utf-8")
        if src.name in EXECUTABLES:
            try:
                os.chmod(dest, 0o755)
            except OSError:
                pass
        actions["wrote"].append(rel_posix)
    return actions


def strip_hooks(target: Path, written: list[str]) -> None:
    """去掉 hooks，只保留 permissions（无 verify 或不需要 Stop 门禁时）。"""
    settings_rel = ".claude/settings.json"
    if settings_rel not in written:
        return
    path = target / settings_rel
    try:
        settings = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return
    settings.pop("hooks", None)
    path.write_text(
        json.dumps(settings, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def untrusted_hooks(target: Path, values: dict[str, str]) -> set[str]:
    """找出已存在但与模板不一致的 hook 脚本。"""
    untrusted: set[str] = set()
    for name, rel in HOOK_TARGETS.items():
        dest = target / rel
        src = VERIFY_TEMPLATE / rel
        if not dest.exists() or not src.exists():
            continue
        expected = render(src.read_text(encoding="utf-8"), values)
        actual = dest.read_text(encoding="utf-8")
        if actual != expected:
            untrusted.add(name)
    return untrusted


def harden_settings(
    target: Path,
    values: dict[str, str],
    written: list[str],
    dry_run: bool,
    venv_untrusted: bool,
) -> list[str]:
    """写入 settings.json 前，剔除可信度不足的 hook。"""
    settings_rel = ".claude/settings.json"
    untrusted_scripts = untrusted_hooks(target, values)
    if venv_untrusted:
        reason = "检测到已存在的 .venv，未确认可信"
        hint = "确认可信后加 --trust-venv 重新运行"
    elif untrusted_scripts:
        reason = "hook 脚本与模板不一致"
        hint = "确认可信后请手动添加"
    else:
        return []
    names = "、".join(sorted(untrusted_scripts)) if untrusted_scripts else "全部 hook"
    if settings_rel not in written:
        return [f"安全：settings.json 已存在，且{reason}（{names}）；未修改，请手动检查 hook"]
    if dry_run:
        return [f"安全：{reason}（{names}），不会生成 hook"]
    path = target / settings_rel
    try:
        settings = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return [f"安全：{reason}，且 settings.json 无法解析；请手动检查 hook"]
    if venv_untrusted:
        settings.pop("hooks", None)
    else:
        hooks = settings.get("hooks") or {}
        for hook_name, entries in list(hooks.items()):
            kept = []
            for entry in entries:
                commands = [
                    item.get("command", "")
                    for item in entry.get("hooks", [])
                    if isinstance(item, dict)
                ]
                if any(
                    name in command for command in commands for name in untrusted_scripts
                ):
                    continue
                kept.append(entry)
            if kept:
                hooks[hook_name] = kept
            else:
                hooks.pop(hook_name, None)
        settings["hooks"] = hooks
        if not hooks:
            settings.pop("hooks", None)
    path.write_text(
        json.dumps(settings, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return [f"安全：{reason}（{names}），已跳过 hook；{hint}"]


def next_step_for(stack: dict[str, str], with_verify: bool) -> str:
    name = stack["name"]
    if with_verify:
        return (
            "填 AGENTS.md 的约定/陷阱/决策；"
            "可选跑 python -I scripts/verify.py；验证真相源仍是 AGENTS.md 命令"
        )
    if name == "generic":
        return "先补全 AGENTS.md 空命令，再按其中「完整验证」跑基线"
    if name == "python-uv":
        return "先跑 uv sync；再按 AGENTS.md「完整验证」（通常是测试命令）"
    if name.startswith("python"):
        return "建 venv 后安装依赖；再按 AGENTS.md「完整验证」"
    return "按 AGENTS.md 安装依赖并跑「完整验证」"


def report(
    title: str,
    target: Path,
    stack_name: str,
    next_step: str,
    actions: dict[str, list[str]],
    dry_run: bool,
) -> None:
    print(title)
    print(f"目标：{target}")
    print(f"技术栈：{stack_name}")
    if dry_run:
        print(f"干跑：计划新建 {len(actions['wrote'])} 个，已存在 {len(actions['kept'])} 个")
        for rel in actions["wrote"]:
            print(f"  计划 {rel}")
        print("提示：加 --apply 写入")
    else:
        print(f"新建：{len(actions['wrote'])}，保留：{len(actions['kept'])}")
    for rel in actions["kept"]:
        print(f"  保留 {rel}（已存在，不覆盖）")
    print(f"下一步：{next_step}")


def hook_python(is_python: bool) -> str:
    """hook 解释器：Python 栈用项目相对 venv；其他栈用 PATH 上的 python。"""
    if not is_python:
        return "python"
    relative = ".venv/Scripts/python.exe" if os.name == "nt" else ".venv/bin/python"
    return "${CLAUDE_PROJECT_DIR}/" + relative


def verify_cmd_line(with_verify: bool, stack: dict[str, str] | None = None) -> str:
    """完整验证：有 verify 脚本用脚本；否则只用已填写的命令（通常是测试）。"""
    if with_verify:
        return "python -I scripts/verify.py"
    if not stack:
        return "（请补全上方测试命令）"
    filled = [stack[key] for key in ("test", "lint", "type") if stack.get(key)]
    if not filled:
        return "（请补全上方测试命令）"
    if len(filled) == 1:
        return filled[0]
    return "依次运行上方已填写的测试 / Lint / 类型检查（空项跳过）"


def placeholder_values(target: Path, *, with_verify: bool) -> dict[str, str]:
    """给智能体填 AGENTS.md 占位符用的建议值。"""
    stack = detect_stack(target)
    is_python = stack["name"].startswith("python")
    return {
        "PROJECT_NAME": target.name or "project",
        "DATE": date.today().isoformat(),
        "INSTALL_CMD": stack["install"],
        "TEST_CMD": stack["test"],
        "LINT_CMD": stack["lint"],
        "TYPECHECK_CMD": stack["type"],
        "VERIFY_CMD": verify_cmd_line(with_verify, stack),
        "PYTHON": hook_python(is_python),
        "STACK": stack["name"],
    }


def plan_entries(
    agents: set[str],
    *,
    with_verify: bool,
    with_gitignore: bool,
) -> list[tuple[str, str]]:
    """(相对路径, 层名) 列表，供 --list 展示来源层。"""
    layer_map: list[tuple[str, Path]] = [("core", CORE_TEMPLATE)]
    if "claude" in agents:
        layer_map.append(("claude", CLAUDE_TEMPLATE))
    if "cursor" in agents:
        layer_map.append(("cursor", CURSOR_TEMPLATE))
    if with_verify:
        layer_map.append(("verify", VERIFY_TEMPLATE))
    seen: set[str] = set()
    out: list[tuple[str, str]] = []
    for name, layer in layer_map:
        for rel in iter_layer_relpaths(layer, with_gitignore=with_gitignore):
            if rel in seen:
                continue
            seen.add(rel)
            out.append((rel, name))
    return out


def init_project(
    target: Path,
    dry_run: bool,
    agents: set[str],
    trust_venv: bool,
    with_gitignore: bool,
    with_verify: bool,
) -> int:
    if target.exists() and not target.is_dir():
        print(f"不是目录：{target}", file=sys.stderr)
        return 1
    stack = detect_stack(target)
    is_python = stack["name"].startswith("python")
    want_claude = "claude" in agents
    want_cursor = "cursor" in agents
    venv_exists = (target / ".venv").exists()
    use_venv_hook = with_verify and want_claude and is_python
    venv_untrusted = use_venv_hook and venv_exists and not trust_venv
    # 提示走 stdout，避免 Windows/PowerShell 把 stderr 渲成「失败红字」
    if use_venv_hook and not venv_exists:
        print(
            "提示：未发现 .venv；Claude Stop hook 需要它。"
            "请先运行 uv sync（uv 项目）或 python -m venv .venv。"
        )
    if not (target / ".gitignore").exists() and not with_gitignore:
        print(
            "提示：未发现 .gitignore；如需生成基础版，确认后加 --with-gitignore。"
        )
    if not with_verify:
        print(
            "提示：未生成 scripts/verify.py；验证命令已写入 AGENTS.md。"
            "需要跨 agent 脚本门禁时加 --with-verify。"
        )
    legacy = (target / "CLAUDE.md").exists() and not (target / "AGENTS.md").exists()
    if legacy:
        if want_claude:
            print(
                "提示：检测到旧版 CLAUDE.md：已保留，不备份。"
                "请把已有内容并入 AGENTS.md，再把 CLAUDE.md 改写为 @AGENTS.md 导入层。"
            )
        else:
            print(
                "提示：检测到旧版 CLAUDE.md：已保留；本次不生成 CLAUDE.md。"
                "建议加 --agents claude，合并内容后再改写为 @AGENTS.md 导入层。"
            )
    values = placeholder_values(target, with_verify=with_verify)
    if not dry_run:
        target.mkdir(parents=True, exist_ok=True)

    layers = [
        copy_tree(CORE_TEMPLATE, target, values, dry_run, with_gitignore=with_gitignore),
    ]
    if want_claude:
        layers.append(copy_tree(CLAUDE_TEMPLATE, target, values, dry_run))
    if want_cursor:
        layers.append(copy_tree(CURSOR_TEMPLATE, target, values, dry_run))
    if with_verify:
        layers.append(copy_tree(VERIFY_TEMPLATE, target, values, dry_run))
    actions = merge_actions(*layers)

    if want_claude:
        if with_verify:
            for warning in harden_settings(
                target, values, actions["wrote"], dry_run, venv_untrusted
            ):
                print(warning, file=sys.stderr)
        else:
            strip_hooks(target, actions["wrote"])
    report(
        "Agentic SWE 初始化（项目）",
        target,
        stack["name"],
        next_step_for(stack, with_verify),
        actions,
        dry_run,
    )
    return 0


def init_global(dry_run: bool) -> int:
    config = Path(os.environ.get("CLAUDE_CONFIG_DIR") or (Path.home() / ".claude"))
    values: dict[str, str] = {}
    actions: dict[str, list[str]] = {"wrote": [], "kept": []}

    claude = GLOBAL_TEMPLATE / "CLAUDE.md"
    dest = config / "CLAUDE.md"
    if dest.exists():
        actions["kept"].append("CLAUDE.md")
    elif dry_run:
        actions["wrote"].append("CLAUDE.md")
    else:
        config.mkdir(parents=True, exist_ok=True)
        dest.write_text(render(claude.read_text(encoding="utf-8"), values), encoding="utf-8")
        actions["wrote"].append("CLAUDE.md")

    rules_dir = config / "rules"
    for src in sorted((GLOBAL_TEMPLATE / "rules").glob("*.md")):
        dest = rules_dir / src.name
        if dest.exists():
            actions["kept"].append(f"rules/{src.name}")
            continue
        if dry_run:
            actions["wrote"].append(f"rules/{src.name}")
            continue
        rules_dir.mkdir(parents=True, exist_ok=True)
        dest.write_text(render(src.read_text(encoding="utf-8"), values), encoding="utf-8")
        actions["wrote"].append(f"rules/{src.name}")

    lessons = config / "lessons.md"
    if lessons.exists():
        actions["kept"].append("lessons.md")
    elif dry_run:
        actions["wrote"].append("lessons.md")
    else:
        lessons.write_text(
            (GLOBAL_TEMPLATE / "lessons.md").read_text(encoding="utf-8"), encoding="utf-8"
        )
        actions["wrote"].append("lessons.md")

    report(
        "Agentic SWE 初始化（全局）",
        config,
        "global",
        "注意：未修改 ~/.claude/settings.json；全局权限请自行决定",
        actions,
        dry_run,
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure:
            reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(
        description="agentic-swe init：--list / --stack / --apply / 验收"
    )
    parser.add_argument("--target", default=".", help="项目目录（默认当前目录）")
    parser.add_argument("--global", dest="global_install", action="store_true")
    parser.add_argument("--list", action="store_true", help="打印应存在路径及层（不验收）")
    parser.add_argument("--stack", action="store_true", help="打印占位符建议 JSON（不验收）")
    parser.add_argument(
        "--apply",
        action="store_true",
        help="创建：只写入缺失文件（不覆盖）",
    )
    parser.add_argument("--dry-run", action="store_true", help="只打印计划（可与 --apply 互斥）")
    parser.add_argument("--agents", "--hosts", dest="agents", default="agents")
    parser.add_argument("--trust-venv", action="store_true")
    parser.add_argument("--with-gitignore", action="store_true")
    parser.add_argument("--with-verify", action="store_true")
    args = parser.parse_args(argv)

    if args.global_install:
        if args.list:
            print(f"# scaffold={SCAFFOLD.as_posix()}")
            print("# layer=global")
            for rel in expected_global_relpaths():
                print(f"{rel}\tglobal")
            return 0
        if args.stack:
            config = Path(os.environ.get("CLAUDE_CONFIG_DIR") or (Path.home() / ".claude"))
            print(json.dumps({"config": str(config), "stack": "global"}, ensure_ascii=False))
            return 0
        if args.apply or args.dry_run:
            return init_global(dry_run=not (args.apply and not args.dry_run))
        errors = check_global(
            Path(os.environ.get("CLAUDE_CONFIG_DIR") or (Path.home() / ".claude"))
        )
        if errors:
            print("[check_init] FAIL (global)", file=sys.stderr)
            for err in errors:
                print(f"  - {err}", file=sys.stderr)
            return 1
        print(f"[check_init] OK (global) {len(expected_global_relpaths())} files")
        return 0

    target = Path(args.target).resolve()
    if args.stack:
        print(
            json.dumps(
                placeholder_values(target, with_verify=args.with_verify),
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    agents = parse_agents(args.agents)
    entries = plan_entries(
        agents,
        with_verify=args.with_verify,
        with_gitignore=args.with_gitignore,
    )
    if args.list:
        print(f"# scaffold={SCAFFOLD.as_posix()}")
        for rel, layer in entries:
            print(f"{rel}\t{layer}")
        return 0

    if args.apply or args.dry_run:
        return init_project(
            target,
            dry_run=not (args.apply and not args.dry_run),
            agents=agents,
            trust_venv=args.trust_venv,
            with_gitignore=args.with_gitignore,
            with_verify=args.with_verify,
        )

    errors = check_project(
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
    print(f"[check_init] OK ({target}) {len(entries)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
