#!/usr/bin/env python3
"""
Render stage 2 of an AI fullstack coordination repository from YAML config.
"""

from __future__ import annotations

import argparse
import shutil
import textwrap
from pathlib import Path

import yaml


DEFAULT_DOC_DIRS = {
    "prd": "prd",
    "development": "development",
    "docs": "docs",
    "tests": "tests",
    "fixes": "fixes",
}

SKILL_INSTALL_SOURCE_DIR = Path(__file__).resolve().parents[2] / "skill-install"

README_TEMPLATE = """
    # __WORKSPACE_DISPLAY_NAME__

    面向 AI Agent 的跨应用全栈协同仓，用于统一沉淀需求、方案、实施确认、测试与评审材料，并协调多个应用仓的后续开发。

    ## 协同仓概览

    - 协同仓标识：`__WORKSPACE_NAME__`
    - 目标：__WORKSPACE_GOAL__
    - 负责人：__OWNER__
    - 默认跨应用 skill：`.codex/skills/cross-app-fullstack-dev`
    - 批量安装工具：`skill-install/install-skills.py`

    ## 应用清单

    | 标识 | 显示名称 | 类型 | 仓库名 | 默认分支 | 推荐 Skill |
    | --- | --- | --- | --- | --- | --- |
    __APP_TABLE__

    本机仓库绝对路径只保留在 `local-env.yaml` / `local-env.example.yaml`，不要写入共享文档。

    ## 共享输出目录

    | 目录 | 用途 |
    | --- | --- |
    | `__DIR_PRD__` | 原始需求、PRD、原型或设计输入材料 |
    | `__DIR_DEVELOPMENT__` | 方案设计、实施确认、任务拆解等开发阶段文档 |
    | `__DIR_DOCS__` | 通用规则、应用清单、协同约定 |
    | `__DIR_TESTS__` | 测试方案、验证结果、联调记录 |
    | `__DIR_FIXES__` | 缺陷修复、问题复盘、补丁说明 |

    ## Skill 初始化

    - 根目录 `skill-install/` 已初始化，供仓级批量下发应用 skill 使用
    - 默认协同 skill 已安装到 `.codex/skills/cross-app-fullstack-dev`
    - 如需批量给应用仓安装推荐 skill，先查看 `skill-install/README.md`
    - 当应用配置和扫描结果稳定后，先预览 skill 安装计划，再征求用户确认后执行安装

    ## 协同流程

    1. 先读本 README，确认受影响应用与输出目录。
    2. 再读 `local-env.yaml` / `local-env.example.yaml`，定位本机仓库路径和默认分支。
    3. 跨应用需求默认先使用 `$cross-app-fullstack-dev` 做应用识别、分支核对和阶段产物沉淀。
    4. 方案、实施确认、测试与评审材料统一落到上面的共享目录，不要散落在根目录。
    5. 当应用配置和扫描结果稳定后，先预览每个应用的 skill 安装计划并征求用户确认。
    6. 如需给各应用仓同步推荐 skill，可使用 `skill-install/install-skills.py`。
    7. 进入具体编码后，再把任务分发给各应用最合适的 skill。
    8. 每个阶段结束后先汇总结论与落盘位置，再继续下一阶段。

    ## 推荐后续 Skill

    - 跨应用协调：`$cross-app-fullstack-dev`
    - 具体应用实现：参考 [__APP_INVENTORY_LINK_LABEL__](__APP_INVENTORY_LINK_TARGET__) 中每个应用的推荐 skill
"""

APP_INVENTORY_TEMPLATE = """
    # 应用清单

    共享应用清单只记录逻辑信息、职责边界和推荐 skill。
    本机绝对路径仍然只放在 `local-env.yaml` / `local-env.example.yaml`。

    __APP_DETAILS__
"""

AGENTS_TEMPLATE = """
    默认使用 `.codex/skills/cross-app-fullstack-dev` 处理跨应用全栈协同任务。

    开始任何跨应用需求前：

    1. 先读根目录 `README.md`
    2. 再读 `local-env.yaml` 或 `local-env.example.yaml`
    3. 先明确受影响应用、当前分支和阶段产物落盘目录
    4. 如需批量同步推荐 skill，可使用 `skill-install/install-skills.py`
    5. 安装应用 skill 前先给出计划并征求用户确认

    进入具体应用实现后，再切换到各应用对应的专用 skill。
"""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="生成 AI 全栈跨应用协同仓的第二阶段文档。",
    )
    parser.add_argument("--project-dir", required=True, help="阶段一生成的协同仓目录")
    parser.add_argument("--config", help="配置文件路径，默认读取 local-env.yaml 或 local-env.example.yaml")
    parser.add_argument(
        "--skip-cross-app-skill",
        action="store_true",
        help="跳过安装 .codex/skills/cross-app-fullstack-dev",
    )
    return parser.parse_args()


def normalize_text(raw: str) -> str:
    return textwrap.dedent(raw).strip() + "\n"


def write_file(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def escape_cell(value: str) -> str:
    return value.replace("|", "\\|").replace("\n", "<br>")


def resolve_config_path(project_dir: Path, explicit_config: str | None) -> Path:
    if explicit_config:
        config_path = Path(explicit_config).resolve()
        if not config_path.exists():
            raise FileNotFoundError(f"未找到配置文件: {config_path}")
        return config_path

    candidates = [project_dir / "local-env.yaml", project_dir / "local-env.example.yaml"]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    raise FileNotFoundError(
        "未找到配置文件。期望在协同仓目录下存在 local-env.yaml 或 local-env.example.yaml。"
    )


def load_yaml(path: Path) -> dict[str, object]:
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if not isinstance(data, dict):
        raise ValueError("YAML 顶层内容必须是对象映射。")
    return data


def ensure_string(value: object, field_name: str, default: str | None = None) -> str:
    if value is None:
        if default is not None:
            return default
        raise ValueError(f"缺少必填字段: {field_name}")
    if not isinstance(value, str):
        raise ValueError(f"字段必须是字符串: {field_name}")
    text = value.strip()
    if not text:
        if default is not None:
            return default
        raise ValueError(f"字段不能为空: {field_name}")
    return text


def build_doc_dirs(raw_doc_dirs: object) -> dict[str, str]:
    result = dict(DEFAULT_DOC_DIRS)
    if raw_doc_dirs is None:
        return result
    if not isinstance(raw_doc_dirs, dict):
        raise ValueError("字段 doc_dirs 提供时必须是对象映射。")
    for key, default_value in DEFAULT_DOC_DIRS.items():
        raw_value = raw_doc_dirs.get(key, default_value)
        result[key] = ensure_string(raw_value, f"doc_dirs.{key}")
    return result


def normalize_string_list(raw_value: object, field_name: str) -> list[str]:
    if raw_value is None:
        return []
    if not isinstance(raw_value, list):
        raise ValueError(f"字段必须是列表: {field_name}")
    items: list[str] = []
    for index, item in enumerate(raw_value):
        items.append(ensure_string(item, f"{field_name}[{index}]"))
    return items


def build_apps(raw_apps: object) -> list[dict[str, object]]:
    if not isinstance(raw_apps, list) or not raw_apps:
        raise ValueError("阶段二要求 apps 必须是非空列表。")

    apps: list[dict[str, object]] = []
    for index, raw_app in enumerate(raw_apps):
        if not isinstance(raw_app, dict):
            raise ValueError(f"apps[{index}] 必须是对象映射。")
        key = ensure_string(raw_app.get("key"), f"apps[{index}].key")
        repo_name = ensure_string(raw_app.get("repo_name"), f"apps[{index}].repo_name")
        local_path = ensure_string(raw_app.get("local_path"), f"apps[{index}].local_path")
        apps.append(
            {
                "key": key,
                "display_name": ensure_string(raw_app.get("display_name"), f"apps[{index}].display_name", key),
                "kind": ensure_string(raw_app.get("kind"), f"apps[{index}].kind", "待补充"),
                "repo_name": repo_name,
                "local_path": local_path,
                "default_branch": ensure_string(
                    raw_app.get("default_branch"),
                    f"apps[{index}].default_branch",
                    "待补充",
                ),
                "preferred_skill": ensure_string(
                    raw_app.get("preferred_skill"),
                    f"apps[{index}].preferred_skill",
                    "待补充",
                ),
                "responsibilities": normalize_string_list(
                    raw_app.get("responsibilities"),
                    f"apps[{index}].responsibilities",
                ),
                "notes": ensure_string(raw_app.get("notes"), f"apps[{index}].notes", ""),
            }
        )
    return apps


def build_context(project_dir: Path, data: dict[str, object]) -> dict[str, object]:
    workspace_name = ensure_string(data.get("workspace_name"), "workspace_name", project_dir.name)
    workspace_display_name = ensure_string(
        data.get("workspace_display_name"),
        "workspace_display_name",
        workspace_name,
    )
    workspace_goal = ensure_string(
        data.get("workspace_goal"),
        "workspace_goal",
        "用于承接多仓库、跨前后端、跨应用的需求、方案、实施确认、测试与评审协同。",
    )
    owner = ensure_string(data.get("owner"), "owner", "待补充")
    doc_dirs = build_doc_dirs(data.get("doc_dirs"))
    apps = build_apps(data.get("apps"))
    return {
        "workspace_name": workspace_name,
        "workspace_display_name": workspace_display_name,
        "workspace_goal": workspace_goal,
        "owner": owner,
        "doc_dirs": doc_dirs,
        "apps": apps,
    }


def render_app_table(apps: list[dict[str, object]]) -> str:
    rows = []
    for app in apps:
        rows.append(
            "| {key} | {display_name} | {kind} | {repo_name} | {default_branch} | {preferred_skill} |".format(
                key=escape_cell(str(app["key"])),
                display_name=escape_cell(str(app["display_name"])),
                kind=escape_cell(str(app["kind"])),
                repo_name=escape_cell(str(app["repo_name"])),
                default_branch=escape_cell(str(app["default_branch"])),
                preferred_skill=escape_cell(str(app["preferred_skill"])),
            )
        )
    return "\n".join(rows)


def render_app_details(apps: list[dict[str, object]]) -> str:
    sections = []
    for app in apps:
        responsibilities = app["responsibilities"]
        responsibility_lines = "\n".join(f"- {item}" for item in responsibilities) if responsibilities else "- 待补充职责边界"
        notes = str(app["notes"]).strip() or "待补充"
        sections.append(
            "\n".join(
                [
                    f"## {app['display_name']}",
                    "",
                    f"- Key: `{app['key']}`",
                    f"- Kind: `{app['kind']}`",
                    f"- Repo: `{app['repo_name']}`",
                    f"- Default Branch: `{app['default_branch']}`",
                    f"- Preferred Skill: `{app['preferred_skill']}`",
                    "",
                    "职责：",
                    responsibility_lines,
                    "",
                    "备注：",
                    f"- {notes}",
                ]
            )
        )
    return "\n\n".join(sections).rstrip()


def render_readme(context: dict[str, object]) -> str:
    doc_dirs = context["doc_dirs"]
    assert isinstance(doc_dirs, dict)
    inventory_relative_path = f"{doc_dirs['docs']}/app-inventory.md"
    replacements = {
        "__WORKSPACE_NAME__": str(context["workspace_name"]),
        "__WORKSPACE_DISPLAY_NAME__": str(context["workspace_display_name"]),
        "__WORKSPACE_GOAL__": str(context["workspace_goal"]),
        "__OWNER__": str(context["owner"]),
        "__APP_TABLE__": render_app_table(context["apps"]),
        "__DIR_PRD__": str(doc_dirs["prd"]),
        "__DIR_DEVELOPMENT__": str(doc_dirs["development"]),
        "__DIR_DOCS__": str(doc_dirs["docs"]),
        "__DIR_TESTS__": str(doc_dirs["tests"]),
        "__DIR_FIXES__": str(doc_dirs["fixes"]),
        "__APP_INVENTORY_LINK_LABEL__": inventory_relative_path,
        "__APP_INVENTORY_LINK_TARGET__": inventory_relative_path,
    }
    content = normalize_text(README_TEMPLATE)
    for key, value in replacements.items():
        content = content.replace(key, value)
    return content


def render_inventory(context: dict[str, object]) -> str:
    return normalize_text(APP_INVENTORY_TEMPLATE).replace("__APP_DETAILS__", render_app_details(context["apps"]))


def copy_cross_app_skill(project_dir: Path) -> bool:
    source_skill_dir = Path(__file__).resolve().parents[2] / "cross-app-fullstack-dev"
    target_skill_dir = project_dir / ".codex" / "skills" / "cross-app-fullstack-dev"
    if not source_skill_dir.exists():
        print(f"[WARN] 未找到 cross-app-fullstack-dev skill: {source_skill_dir}")
        return False
    target_skill_dir.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(source_skill_dir, target_skill_dir, dirs_exist_ok=True)
    return True


def copy_skill_install(project_dir: Path) -> bool:
    target_dir = project_dir / "skill-install"
    if not SKILL_INSTALL_SOURCE_DIR.exists():
        print(f"[WARN] 未找到 skill-install 来源目录: {SKILL_INSTALL_SOURCE_DIR}")
        return False
    shutil.copytree(SKILL_INSTALL_SOURCE_DIR, target_dir, dirs_exist_ok=True)
    return True


def ensure_directories(project_dir: Path, doc_dirs: dict[str, str]) -> None:
    for directory in doc_dirs.values():
        (project_dir / directory).mkdir(parents=True, exist_ok=True)


def main() -> int:
    args = parse_args()
    project_dir = Path(args.project_dir).resolve()
    if not project_dir.exists():
        print(f"[ERROR] 未找到协同仓目录: {project_dir}")
        return 1

    try:
        config_path = resolve_config_path(project_dir, args.config)
        context = build_context(project_dir, load_yaml(config_path))
    except (FileNotFoundError, ValueError, yaml.YAMLError) as exc:
        print(f"[ERROR] {exc}")
        return 1

    doc_dirs = context["doc_dirs"]
    assert isinstance(doc_dirs, dict)
    ensure_directories(project_dir, doc_dirs)
    inventory_path = project_dir / doc_dirs["docs"] / "app-inventory.md"

    write_file(project_dir / "README.md", render_readme(context))
    write_file(inventory_path, render_inventory(context))
    write_file(project_dir / ".codex" / "AGENTS.md", normalize_text(AGENTS_TEMPLATE))

    skill_install_copied = copy_skill_install(project_dir)
    skill_copied = False
    if not args.skip_cross_app_skill:
        skill_copied = copy_cross_app_skill(project_dir)

    print(f"[OK] Stage 2 coordination docs generated at: {project_dir}")
    print(f"[OK] 配置来源: {config_path}")
    print(f"[OK] Shared docs updated: README.md, {inventory_path.relative_to(project_dir)}, .codex/AGENTS.md")
    if skill_install_copied:
        print("[OK] Initialized skill-install at skill-install/")
    else:
        print("[WARN] skill-install bootstrap was not completed.")
    print("[OK] 应用：")
    for app in context["apps"]:
        print(f"  - {app['key']} -> {app['repo_name']} [{app['local_path']}]")
    if args.skip_cross_app_skill:
        print("[OK] cross-app-fullstack-dev bootstrap skipped by option.")
    elif skill_copied:
        print("[OK] Initialized cross-app-fullstack-dev at .codex/skills/cross-app-fullstack-dev")
    else:
        print("[WARN] cross-app-fullstack-dev bootstrap was not completed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
