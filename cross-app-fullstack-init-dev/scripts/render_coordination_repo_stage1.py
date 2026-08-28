#!/usr/bin/env python3
"""
Render stage 1 of an AI fullstack coordination repository.
"""

from __future__ import annotations

import argparse
import shutil
import textwrap
from pathlib import Path


# 初始化时从 skill 库根目录下的 skill-install/ 复制；也可通过环境变量 SKILL_INSTALL_PATH 覆盖
SKILL_INSTALL_SOURCE_DIR = Path(__file__).resolve().parents[2] / "skill-install"

README_TEMPLATE = """
    # __WORKSPACE_DISPLAY_NAME__

    面向 AI Agent 的跨应用全栈协同仓，目前处于阶段一初始化状态。

    ## 当前状态

    - 已生成基础目录结构
    - 已生成 `local-env.example.yaml`，等待补齐应用清单
    - 已初始化根目录 `skill-install/`，可用于后续批量安装应用 skill
    - 尚未完成共享 README、应用清单文档和默认协同 skill 安装

    ## 仓库目的

    __WORKSPACE_GOAL__

    ## 当前目录结构

    ```text
    __PROJECT_NAME__/
    |- README.md
    |- local-env.example.yaml
    |- skill-install/
    |  |- install-skills.py
    |  \\- README.md
    |- .codex/
    |  \\- AGENTS.md
    |- docs/
    |- prd/
    |- development/
    |- tests/
    \\- fixes/
    ```

    ## 下一步

    1. 完善 `local-env.example.yaml`，或复制为 `local-env.yaml` 后完善。
    2. 为每个应用补齐：`key`、`repo_name`、`local_path`、职责、推荐 skill。
    3. 如需给各应用批量安装 skill，可先查看 `skill-install/README.md`。
    4. 回到 Codex 并继续使用 `$cross-app-fullstack-init-dev` 执行阶段二。
    5. 阶段二完成且应用扫描就绪后，可继续执行第三步预览并确认 skill 安装计划。

    ## 共享约束

    - 共享文档不要写机器专属绝对路径。
    - 本地仓库路径只保留在 `local-env.yaml` / `local-env.example.yaml`。
    - `skill-install/` 是仓级辅助工具目录，不放到 `.codex/` 下面。
    - 业务方案、任务拆解、实施确认、测试记录等内容，在阶段二完成后再按目录约定沉淀。
"""

LOCAL_ENV_TEMPLATE = """
    # 在阶段一完成后填写此文件。
    # 可以直接继续编辑这个示例文件，或复制为 local-env.yaml 后再编辑。
    # 机器专属的本地路径只保留在这里，不要写进共享 markdown 文档。

    workspace_name: "__PROJECT_NAME__"
    workspace_display_name: "__WORKSPACE_DISPLAY_NAME__"
    workspace_goal: "__WORKSPACE_GOAL__"
    owner: "TODO"

    doc_dirs:
      prd: "prd"
      development: "development"
      docs: "docs"
      tests: "tests"
      fixes: "fixes"

    scan:
      enabled: true
      common_roots:
        - "<JAVA_WORKSPACE>"

    skill:
      skill_repo:
        local_path: "<SKILL_REPO_PATH>"
        git_url: ""

    apps:
      - key: "sample-app"
        display_name: "Sample App"
        kind: "frontend-vue"
        repo_name: "sample-app"
        local_path: "D:/replace/with/your/local/repo"
        default_branch: "main"
        preferred_skill: "frontend-vue-dev"
        responsibilities:
          - "请改成该应用的真实职责"
        notes: "请用真实应用清单替换这个示例应用"
"""

AGENTS_TEMPLATE = """
    当前协同仓仍处于初始化阶段。

    在应用清单补齐之前，优先继续使用 `cross-app-fullstack-init-dev` 完成第二步初始化。
    如需把推荐 skill 批量下发到各应用仓，可使用根目录 `skill-install/install-skills.py`。
    第二步完成后，再默认切换到 `.codex/skills/cross-app-fullstack-dev` 处理跨应用协同需求。
    当应用配置和扫描结果稳定后，先给出 skill 安装计划并征求用户确认，再执行实际安装。
"""

GITIGNORE_TEMPLATE = """
    local-env.yaml
    .idea/
    .vscode/
    *.log
"""

DIRECTORIES = [
    ".codex",
    "docs",
    "prd",
    "development",
    "tests",
    "fixes",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="生成 AI 全栈跨应用协同仓的第一阶段骨架。",
    )
    parser.add_argument("--output-dir", required=True, help="协同仓父目录")
    parser.add_argument("--project-name", required=True, help="协同仓目录名")
    parser.add_argument("--workspace-display-name", help="协同仓显示名称")
    parser.add_argument("--workspace-goal", help="协同仓目标说明")
    parser.add_argument("--force", action="store_true", help="覆盖已存在的目标目录")
    return parser.parse_args()


def normalize_text(raw: str) -> str:
    return textwrap.dedent(raw).strip() + "\n"


def render_template(raw: str, replacements: dict[str, str]) -> str:
    content = normalize_text(raw)
    for key, value in replacements.items():
        content = content.replace(key, value)
    return content


def write_file(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def copy_skill_install(project_dir: Path) -> bool:
    target_dir = project_dir / "skill-install"
    if not SKILL_INSTALL_SOURCE_DIR.exists():
        print(f"[WARN] 未找到 skill-install 来源目录: {SKILL_INSTALL_SOURCE_DIR}")
        return False
    shutil.copytree(SKILL_INSTALL_SOURCE_DIR, target_dir, dirs_exist_ok=True)
    return True


def main() -> int:
    args = parse_args()
    output_root = Path(args.output_dir).resolve()
    project_dir = output_root / args.project_name

    if project_dir.exists():
        if not args.force:
            print(f"[ERROR] 目标目录已存在: {project_dir}")
            print("如需覆盖，请加上 --force。")
            return 1
        shutil.rmtree(project_dir)

    workspace_display_name = args.workspace_display_name or args.project_name
    workspace_goal = (
        args.workspace_goal
        or "用于承接多仓库、跨前后端、跨应用的需求、方案、实施确认、测试与评审协同。"
    )

    replacements = {
        "__PROJECT_NAME__": args.project_name,
        "__WORKSPACE_DISPLAY_NAME__": workspace_display_name,
        "__WORKSPACE_GOAL__": workspace_goal,
    }

    for directory in DIRECTORIES:
        (project_dir / directory).mkdir(parents=True, exist_ok=True)

    write_file(project_dir / "README.md", render_template(README_TEMPLATE, replacements))
    write_file(project_dir / "local-env.example.yaml", render_template(LOCAL_ENV_TEMPLATE, replacements))
    write_file(project_dir / ".codex" / "AGENTS.md", normalize_text(AGENTS_TEMPLATE))
    write_file(project_dir / ".gitignore", normalize_text(GITIGNORE_TEMPLATE))

    skill_install_copied = copy_skill_install(project_dir)

    print(f"[OK] Stage 1 coordination repository generated at: {project_dir}")
    print("[OK] Created: README.md, local-env.example.yaml, .codex/AGENTS.md, .gitignore")
    print("[OK] Created directories: .codex, docs, prd, development, tests, fixes")
    if skill_install_copied:
        print("[OK] Initialized skill-install at skill-install/")
    else:
        print("[WARN] skill-install bootstrap was not completed.")
    print("下一步：")
    print("  1. 完善 local-env.example.yaml，或复制为 local-env.yaml 后完善。")
    print("  2. 补齐应用清单。")
    print("  3. 如果计划批量安装项目 skill，请先查看 skill-install/README.md。")
    print("  4. 使用 cross-app-fullstack-init-dev 执行阶段二。")
    print("  5. 当扫描结果稳定后，再预览阶段三的 skill 安装计划。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
