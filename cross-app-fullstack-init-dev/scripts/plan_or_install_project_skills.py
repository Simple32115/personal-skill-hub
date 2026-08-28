#!/usr/bin/env python3
"""
Plan or apply project skill installation based on app config and repo scan.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml


SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPT_DIR.parent
SKILL_HUB_ROOT = SKILL_DIR.parent

IGNORE_SCAN_DIRS = {
    ".git",
    ".idea",
    ".vscode",
    ".cursor",
    ".claude",
    ".agents",
    ".codex",
    "node_modules",
    "target",
    "dist",
    "build",
}

CLIENT_ALIASES = {
    "codex": "codex",
    "cursor": "cursor",
    "claude": "claude-code",
    "claude-code": "claude-code",
    "claude_code": "claude-code",
    "claudecode": "claude-code",
}

KIND_TO_SKILL = {
    "frontend-vue": "frontend-vue-dev",
    "vue": "frontend-vue-dev",
    "frontend": "frontend-vue-dev",
    "backend-cola": "backend-cola-dev",
    "cola": "backend-cola-dev",
    "backend-api": "backend-api-dev",
    "springboot": "backend-api-dev",
    "spring-boot": "backend-api-dev",
    "backend": "backend-api-dev",
    "api-test": "api-test-dev",
}


class SkillInstallPlanError(RuntimeError):
    pass


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="预览或执行各应用仓的 skill 安装。",
    )
    parser.add_argument("--project-dir", required=True, help="协同仓目录")
    parser.add_argument("--config", help="配置文件路径，默认读取 local-env.yaml 或 local-env.example.yaml")
    parser.add_argument("--app", "--apps", nargs="+", help="要处理的应用标识，默认处理配置中的全部应用")
    parser.add_argument("--client", "--clients", nargs="+", help="目标 AI 工具：codex、cursor、claude-code")
    parser.add_argument("--apply", action="store_true", help="在预览后真正执行安装")
    parser.add_argument("--branch", default="beta", help="安装器使用的 skill 仓分支，默认 beta")
    parser.add_argument("--force", action="store_true", help="覆盖已存在的已安装 skill")
    parser.add_argument("--dry-run", action="store_true", help="仅预览安装动作，不写入文件")
    return parser.parse_args()


def resolve_config_path(project_dir: Path, explicit_path: str | None) -> Path:
    candidates = [Path(explicit_path)] if explicit_path else [project_dir / "local-env.yaml", project_dir / "local-env.example.yaml"]
    for candidate in candidates:
        if candidate.is_file():
            return candidate.resolve()
    raise SkillInstallPlanError("未找到配置文件，期望存在 local-env.yaml 或 local-env.example.yaml")


def load_yaml(path: Path) -> dict[str, Any]:
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if not isinstance(data, dict):
        raise SkillInstallPlanError("配置文件顶层必须是对象映射")
    return data


def ensure_mapping(value: Any, name: str) -> dict[str, Any]:
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise SkillInstallPlanError(f"{name} 必须是对象映射")
    return value


def ensure_list(value: Any, name: str) -> list[Any]:
    if value is None:
        return []
    if not isinstance(value, list):
        raise SkillInstallPlanError(f"{name} 必须是列表")
    return value


def normalize_clients(values: list[str] | None) -> list[str]:
    if not values:
        return []
    result: list[str] = []
    seen: set[str] = set()
    for raw in values:
        for item in raw.split(","):
            client = item.strip().lower()
            if not client:
                continue
            canonical = CLIENT_ALIASES.get(client)
            if not canonical:
                supported = ", ".join(sorted(CLIENT_ALIASES))
                raise SkillInstallPlanError(f"不支持的 AI 工具: {client}; 支持: {supported}")
            if canonical not in seen:
                seen.add(canonical)
                result.append(canonical)
    return result


def build_scan_roots(config: dict[str, Any]) -> list[Path]:
    scan_cfg = ensure_mapping(config.get("scan"), "scan")
    if scan_cfg and not bool(scan_cfg.get("enabled", True)):
        return []
    roots = []
    for raw in ensure_list(scan_cfg.get("common_roots"), "scan.common_roots"):
        root = Path(str(raw)).expanduser()
        if root.is_dir():
            roots.append(root.resolve())
    return roots


def build_apps(config: dict[str, Any], selected: list[str] | None) -> list[dict[str, Any]]:
    apps_raw = ensure_list(config.get("apps"), "apps")
    selected_set = set(selected or [])
    apps: list[dict[str, Any]] = []
    for index, raw_app in enumerate(apps_raw):
        if not isinstance(raw_app, dict):
            raise SkillInstallPlanError(f"apps[{index}] 必须是对象映射")
        key = str(raw_app.get("key") or "").strip()
        if not key:
            raise SkillInstallPlanError(f"apps[{index}].key 为必填项")
        if selected_set and key not in selected_set:
            continue
        apps.append(raw_app)

    if selected_set:
        found = {str(app.get("key")).strip() for app in apps}
        missing = sorted(selected_set - found)
        if missing:
            raise SkillInstallPlanError(f"配置中未找到所选应用: {', '.join(missing)}")

    if not apps:
        raise SkillInstallPlanError("没有可用于生成计划的应用")
    return apps


def resolve_app_path(app_cfg: dict[str, Any], scan_roots: list[Path]) -> Path | None:
    local_path = str(app_cfg.get("local_path") or "").strip()
    if local_path:
        candidate = Path(local_path).expanduser()
        if candidate.is_dir():
            return candidate.resolve()

    names = [str(app_cfg.get("repo_name") or "").strip(), str(app_cfg.get("key") or "").strip()]
    for name in names:
        if not name:
            continue
        for root in scan_roots:
            direct = root / name
            if direct.is_dir():
                return direct.resolve()
            matches = find_repo_candidates(root, name, max_depth=4)
            if matches:
                return matches[0]
    return None


def find_repo_candidates(root: Path, repo_name: str, max_depth: int) -> list[Path]:
    results: list[Path] = []
    root = root.resolve()
    for current_root, dir_names, _ in os.walk(root):
        current = Path(current_root)
        depth = len(current.relative_to(root).parts)
        dir_names[:] = [
            name for name in dir_names
            if name not in IGNORE_SCAN_DIRS and depth < max_depth
        ]
        if repo_name in dir_names:
            results.append((current / repo_name).resolve())
    results.sort(key=lambda path: (len(path.parts), str(path).lower()))
    return results


def infer_skill(app_cfg: dict[str, Any], app_path: Path | None) -> tuple[str | None, str]:
    preferred_skill = str(app_cfg.get("preferred_skill") or "").strip()
    if preferred_skill:
        return preferred_skill, "用户显式配置"

    kind = str(app_cfg.get("kind") or "").strip().lower()
    if kind in KIND_TO_SKILL:
        return KIND_TO_SKILL[kind], f"按 kind 推荐:{kind}"

    if app_path:
        inferred = detect_skill_from_repo(app_path)
        if inferred:
            return inferred, "按仓库扫描推荐"

    return None, "未配置且无法自动推荐"


def detect_skill_from_repo(app_path: Path) -> str | None:
    if is_vue_repo(app_path):
        return "frontend-vue-dev"
    if is_cola_repo(app_path):
        return "backend-cola-dev"
    if is_java_backend_repo(app_path):
        return "backend-api-dev"
    return None


def is_vue_repo(app_path: Path) -> bool:
    if not (app_path / "package.json").is_file():
        return False
    markers = [
        app_path / "src" / "App.vue",
        app_path / "src" / "pages",
        app_path / "src" / "views",
        app_path / "vite.config.ts",
        app_path / "vite.config.js",
        app_path / "vue.config.js",
    ]
    return any(marker.exists() for marker in markers)


def is_cola_repo(app_path: Path) -> bool:
    if not (app_path / "pom.xml").is_file():
        return False
    expected = {"adapter", "app", "domain", "infrastructure", "start", "client"}
    present = 0
    for child in app_path.iterdir():
        if not child.is_dir():
            continue
        name = child.name.lower()
        if name in expected or any(name.endswith(f"-{token}") for token in expected):
            present += 1
    return present >= 4


def is_java_backend_repo(app_path: Path) -> bool:
    return (app_path / "pom.xml").is_file() and (app_path / "src").exists()


def resolve_skill_repo_settings(config: dict[str, Any]) -> tuple[str | None, str | None]:
    skill_cfg = ensure_mapping(config.get("skill"), "skill")
    repo_cfg = ensure_mapping(skill_cfg.get("skill_repo"), "skill.skill_repo")
    local_path = str(repo_cfg.get("local_path") or "").strip() or None
    git_url = str(repo_cfg.get("git_url") or "").strip() or None

    if local_path and Path(local_path).expanduser().is_dir():
        return str(Path(local_path).expanduser().resolve()), git_url
    if SKILL_HUB_ROOT.is_dir():
        return str(SKILL_HUB_ROOT.resolve()), git_url
    return None, git_url


def build_install_config(
    project_dir: Path,
    config: dict[str, Any],
    plan_items: list[dict[str, Any]],
    local_repo_path: str | None,
    git_url: str | None,
) -> Path:
    install_data: dict[str, Any] = {
        "skill": {
            "skill_repo": {
                "local_path": local_repo_path or "",
                "git_url": git_url or "",
            }
        },
        "scan": {
            "enabled": True,
            "common_roots": [str(path) for path in build_scan_roots(config)],
        },
        "repositories": {},
    }

    repositories = install_data["repositories"]
    assert isinstance(repositories, dict)
    for item in plan_items:
        if item["skill_name"] and item["app_path"]:
            repositories[item["key"]] = {
                "local_path": str(item["app_path"]),
                "preferred_skill": item["skill_name"],
            }

    temp_dir = project_dir / ".codex" / "tmp"
    temp_dir.mkdir(parents=True, exist_ok=True)
    temp_path = temp_dir / "skill-install.generated.yaml"
    temp_path.write_text(
        yaml.safe_dump(install_data, allow_unicode=True, sort_keys=False),
        encoding="utf-8",
    )
    return temp_path


def render_plan(plan_items: list[dict[str, Any]], config_path: Path, project_dir: Path) -> None:
    print(f"协同仓: {project_dir}")
    print(f"配置文件: {config_path}")
    print("Skill 安装计划：")
    for item in plan_items:
        print(f"- 应用: {item['key']}")
        print(f"  仓库名: {item['repo_name']}")
        print(f"  路径: {item['app_path'] or '未找到'}")
        print(f"  Skill: {item['skill_name'] or '未解析'}")
        print(f"  来源: {item['skill_source']}")
        print(f"  状态: {item['status']}")


def run_install(
    project_dir: Path,
    install_config_path: Path,
    clients: list[str],
    selected_apps: list[str],
    branch: str,
    force: bool,
    dry_run: bool,
    local_repo_path: str | None,
    git_url: str | None,
) -> int:
    installer_path = project_dir / "skill-install" / "install-skills.py"
    if not installer_path.is_file():
        raise SkillInstallPlanError(f"未找到安装器脚本: {installer_path}")

    command = [
        sys.executable,
        str(installer_path),
        "--config",
        str(install_config_path),
        "--branch",
        branch,
        "--client",
        *clients,
        "--app",
        *selected_apps,
    ]

    if local_repo_path:
        command.extend(["--repo-source", "local", "--skill-repo-path", local_repo_path])
    elif git_url:
        command.extend(["--repo-source", "git", "--skill-repo-url", git_url])

    if force:
        command.append("--force")
    if dry_run:
        command.append("--dry-run")

    return subprocess.run(command, check=False).returncode


def main() -> int:
    args = parse_args()
    project_dir = Path(args.project_dir).resolve()
    if not project_dir.is_dir():
        raise SkillInstallPlanError(f"未找到协同仓目录: {project_dir}")

    config_path = resolve_config_path(project_dir, args.config)
    config = load_yaml(config_path)
    scan_roots = build_scan_roots(config)
    apps = build_apps(config, args.app)
    clients = normalize_clients(args.client)

    plan_items: list[dict[str, Any]] = []
    installable_apps: list[str] = []
    for app_cfg in apps:
        key = str(app_cfg.get("key") or "").strip()
        repo_name = str(app_cfg.get("repo_name") or "").strip() or key
        app_path = resolve_app_path(app_cfg, scan_roots)
        skill_name, skill_source = infer_skill(app_cfg, app_path)
        status = "可安装"
        if not app_path:
            status = "缺少项目路径"
        elif not skill_name:
            status = "缺少 skill 推荐"
        else:
            installable_apps.append(key)
        plan_items.append(
            {
                "key": key,
                "repo_name": repo_name,
                "app_path": app_path,
                "skill_name": skill_name,
                "skill_source": skill_source,
                "status": status,
            }
        )

    render_plan(plan_items, config_path, project_dir)
    print()
    print(f"可安装应用数: {len(installable_apps)} / {len(plan_items)}")

    if not args.apply:
        print("下一步：")
        print("  1. 询问用户是否要把这些 skill 安装到目标项目中。")
        print("  2. 如果确认，再收集要安装到哪些 AI 工具：codex、cursor、claude-code。")
        print(f"  3. 之后使用 --apply --client <client...> --project-dir {project_dir} 重新执行。")
        return 0

    if not clients:
        raise SkillInstallPlanError("使用 --apply 时必须提供 --client")
    if not installable_apps:
        raise SkillInstallPlanError("没有可安装的应用，无需执行安装")

    local_repo_path, git_url = resolve_skill_repo_settings(config)
    install_config_path = build_install_config(project_dir, config, plan_items, local_repo_path, git_url)
    print(f"已生成安装器配置: {install_config_path}")

    return run_install(
        project_dir=project_dir,
        install_config_path=install_config_path,
        clients=clients,
        selected_apps=installable_apps,
        branch=args.branch,
        force=args.force,
        dry_run=args.dry_run,
        local_repo_path=local_repo_path,
        git_url=git_url,
    )


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except SkillInstallPlanError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1)
