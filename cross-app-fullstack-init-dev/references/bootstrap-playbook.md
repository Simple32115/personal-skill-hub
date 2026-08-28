# 初始化手册

## 目标

初始化一个专门用于跨应用全栈协同的协调仓。
第一阶段保持轻量骨架，第二阶段完善成可用的协调中心，第三阶段在用户确认后按计划把推荐 skill 安装到各应用项目。

## 阶段判断

以下情况使用第一阶段：

- The target coordination repository does not exist yet
- The user only knows the rough workspace purpose
- 应用清单还未补齐

以下情况使用第二阶段：

- Stage 1 has already created the base repository
- The user has filled `local-env.yaml` or `local-env.example.yaml`
- The app list is stable enough to generate shared README and coordination docs

以下情况使用第三阶段：

- Stage 2 has already completed
- App config and local repo scan results are stable
- The user wants help installing skills into each app project

## 第一阶段默认行为

- Default shared directories: `prd/`, `development/`, `docs/`, `tests/`, `fixes/`
- Default config file name: `local-env.example.yaml`
- Default repo helper bootstrap: copy `skill-install/` into the repository root
- Default behavior: create a stage-1 README draft and stop for user input

Recommended minimum inputs:

- `output_dir`
- `project_name`
- Optional `workspace_display_name`
- Optional `workspace_goal`

## 第二阶段默认行为

- Prefer `local-env.yaml`; fall back to `local-env.example.yaml`
- Re-copy `skill-install/` into the repository root as a safeguard
- Copy `cross-app-fullstack-dev` into `.codex/skills/cross-app-fullstack-dev`
- Generate or refresh:
  - `README.md`
  - `docs/app-inventory.md`
  - `.codex/AGENTS.md`

Recommended minimum config completeness:

- `apps[*].key`
- `apps[*].repo_name`
- `apps[*].local_path`

Helpful but optional fields:

- `workspace_display_name`
- `workspace_goal`
- `owner`
- `doc_dirs`
- `scan.common_roots`
- `skill.skill_repo.local_path`
- `apps[*].display_name`
- `apps[*].default_branch`
- `apps[*].preferred_skill`
- `apps[*].responsibilities`
- `apps[*].notes`

## 第三阶段默认行为

- Preview the installation plan before any project skill is installed
- 优先使用已配置的 `preferred_skill`，未配置时再回退到按 kind 或仓库扫描推荐
- Ask the user to confirm before running the installer
- 需要明确目标 AI 工具列表：`codex`、`cursor` 或 `claude-code`
- Reuse the repository-root `skill-install/install-skills.py` for actual installation

## 验证清单

第一阶段后：

- Confirm the target repo contains the expected top-level directories
- Confirm `local-env.example.yaml` exists and still contains a clear example block
- Confirm `skill-install/install-skills.py` and `skill-install/README.md` exist
- 确认 `README.md` 已明确说明当前仓还在等待应用清单补齐

第二阶段后：

- 确认 `README.md` 已包含应用清单、共享输出目录和协同流程规则
- Confirm machine-specific absolute paths are not written into shared markdown files
- Confirm `skill-install/` still exists at the repository root
- Confirm `.codex/skills/cross-app-fullstack-dev` exists unless explicitly skipped
- Confirm `.codex/AGENTS.md` now points future work to `cross-app-fullstack-dev`

第三阶段预览后：

- 确认每个应用都展示了已配置的 skill 或推荐来源
- 确认缺少项目路径或未解析 skill 的情况都被明确标出
- Confirm the user is asked whether to install and for which AI client

第三阶段执行安装后：

- Confirm the installer command targets only confirmed apps
- Confirm the selected AI client directories receive the installed skills
- Confirm existing skills are not replaced unless `--force` was explicitly requested

## 交付模式

第一阶段汇报时：

1. Say the coordination repo skeleton is ready
2. Point the user to `local-env.example.yaml`
3. Ask them to fill or copy it, then continue with stage 2

第二阶段汇报时：

1. Say the coordination README and inventory docs are ready
2. Mention whether `cross-app-fullstack-dev` was installed
3. Mention any assumptions or missing app metadata that still need refinement

第三阶段预览汇报时：

1. 汇总每个应用是“用户已配置”还是“系统推荐”的 skill
2. Ask whether to install them into the target projects
3. Ask which AI client(s) should receive the skills

第三阶段安装汇报时：

1. Say which apps were installed
2. Say which AI client directories were targeted
3. Mention any missing repos or unresolved skills that were skipped
