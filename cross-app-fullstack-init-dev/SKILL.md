---
name: cross-app-fullstack-init-dev
description: 为 AI 全栈跨应用协同仓提供三步初始化脚手架与文档生成指引。用于从 0 到 1 创建专门承接多仓库、跨前后端、跨应用协同需求的协调仓：第一步生成基础目录结构、README 初稿、`local-env.example.yaml` 应用清单模板，并把根目录 `skill-install/` 一起初始化进去；第二步在用户补齐配置清单后完善 README、应用清单文档、`.codex` 引导，并默认安装 `cross-app-fullstack-dev`；第三步在应用配置与扫描结果稳定后，基于用户显式配置的 skill 或自动扫描推荐的 skill 生成安装计划，征求用户确认，并根据用户使用的 AI 工具把 skill 安装到对应项目里。当用户提到初始化 AI 全栈协调仓、初始化跨应用协同仓、多仓库协调仓、生成 `local-env.example.yaml`、补齐跨应用 README、初始化 `skill-install` 工具目录、批量安装项目 skill 时使用。
---

# Cross App Fullstack Init Dev

## Overview

先把“跨应用协同仓初始化”拆成三步：先稳定产出仓库骨架、配置模板和 `skill-install/` 工具目录，再根据用户补齐的应用清单生成共享 README 和协同约定，最后在用户确认后把推荐 skill 安装到各应用项目。这个 skill 的目标不是生成业务代码，而是为后续 `$cross-app-fullstack-dev` 的使用准备一个可持续维护的协调仓。

## Read References

始终先读：

| File | 作用 |
| --- | --- |
| [references/bootstrap-playbook.md](references/bootstrap-playbook.md) | 三阶段初始化流程、默认决策、交付边界与验证清单 |
| [references/scaffold-spec.md](references/scaffold-spec.md) | 阶段一/阶段二/阶段三生成物、`skill-install/` 约定、`local-env.example.yaml` 配置结构与输出规则 |

## Workflow

1. 先确认这是“初始化协调仓”、还是“补第二步文档”、还是“预览/执行第三步 skill 安装”。
2. 做第一步时，优先运行 `scripts/render_coordination_repo_stage1.py`，不要手写整套目录和模板文件。
3. 第一阶段默认一起初始化根目录 `skill-install/`，供后续批量安装应用 skill 使用。
4. 第一阶段完成后明确停下，让用户补齐 `local-env.example.yaml` 或复制为 `local-env.yaml` 后补齐应用清单。
5. 做第二步时，优先运行 `scripts/render_coordination_repo_stage2.py`，基于用户填写的配置生成共享 README、应用清单文档与 `.codex/AGENTS.md`。
6. 第二步默认把 `cross-app-fullstack-dev` 初始化到目标仓的 `.codex/skills/cross-app-fullstack-dev`，并再次兜底补齐 `skill-install/`。
7. 第三步先运行 `scripts/plan_or_install_project_skills.py` 预览安装计划，不要未经确认直接安装 skill。
8. 用户确认后，再用 `scripts/plan_or_install_project_skills.py --apply --client <client...>` 根据其 AI 工具把 skill 安装到对应项目目录。
9. 交付时明确区分共享文档与本机配置：共享 README 不写机器专属绝对路径，本地仓路径只保留在 `local-env.yaml` / `local-env.example.yaml`。

## Required Inputs

第一步最少确认：

- `output_dir`：目标父目录
- `project_name`：协同仓目录名
- 是否直接生成文件
- 可选的 `workspace_display_name` / `workspace_goal`

第二步最少确认：

- `project_dir`：已完成第一步的协同仓目录
- `config_path`：优先读取 `local-env.yaml`，若不存在则回退读取 `local-env.example.yaml`
- `apps` 至少已补齐 `key / repo_name / local_path`

第三步最少确认：

- `project_dir`：已完成第二步的协同仓目录
- 用户是否确认开始安装应用 skill
- 用户使用的 AI 工具：`codex` / `cursor` / `claude-code`

若用户没把所有信息都给全：

- 第一阶段可以按保守默认值继续生成
- 第二阶段不要跳过应用清单完整性校验；缺关键字段时先提示用户补齐，再继续生成共享文档
- 第三阶段不要跳过确认；没有明确确认安装时，只输出计划，不执行安装

## Stage 1

运行：

```bash
py -3 scripts/render_coordination_repo_stage1.py ^
  --output-dir <target-parent-dir> ^
  --project-name <project-name> ^
  [--workspace-display-name <display-name>] ^
  [--workspace-goal <goal>] ^
  [--force]
```

第一步应当产出：

- 协同仓基础目录结构
- `README.md` 初稿，明确仓用途、阶段状态与下一步动作
- `local-env.example.yaml`，让用户补齐应用清单与本地仓映射
- 根目录 `skill-install/`，包含 `install-skills.py` 和 `README.md`
- `.codex/AGENTS.md` 初稿，提示当前仓还处于初始化阶段
- `prd/`、`development/`、`docs/`、`tests/`、`fixes/` 等基础目录

第一步结束后必须停下，提示用户：

- 完善应用清单
- 明确每个应用的职责、仓库名、默认分支和本地路径
- 如需后续批量下发应用 skill，可查看 `skill-install/README.md`
- 完成后再继续第二步

## Stage 2

运行：

```bash
py -3 scripts/render_coordination_repo_stage2.py ^
  --project-dir <project-dir> ^
  [--config <config-path>] ^
  [--skip-cross-app-skill]
```

第二步默认做这些事：

- 读取用户补齐后的配置清单
- 完整生成 `README.md`，把应用清单、目录约定、协同流程和 `skill-install/` 用法写清楚
- 生成 `docs/app-inventory.md`，沉淀每个应用的职责与推荐 skill
- 更新 `.codex/AGENTS.md`，把后续跨应用协同默认引导到 `$cross-app-fullstack-dev`
- 默认复制 `cross-app-fullstack-dev` 到目标仓 `.codex/skills/`
- 再次兜底初始化根目录 `skill-install/`

## Stage 3

先预览：

```bash
py -3 scripts/plan_or_install_project_skills.py ^
  --project-dir <project-dir> ^
  [--config <config-path>] ^
  [--app <app-key...>]
```

用户确认后执行安装：

```bash
py -3 scripts/plan_or_install_project_skills.py ^
  --project-dir <project-dir> ^
  --apply ^
  --client codex
```

或：

```bash
py -3 scripts/plan_or_install_project_skills.py ^
  --project-dir <project-dir> ^
  --apply ^
  --client cursor claude-code ^
  [--force]
```

第三步默认做这些事：

- 读取 `apps` 配置和可选的 `scan.common_roots`
- 优先使用用户显式配置的 `preferred_skill`
- 未配置时，按 `kind` 或本地仓结构自动推荐 skill
- 先输出每个应用的安装计划、推荐来源和是否可安装
- 只有在用户明确确认后，才调用目标仓中的 `skill-install/install-skills.py` 执行真实安装
- 安装时根据用户使用的 AI 工具写入对应目录

## Core Rules

- README 必须成为共享协同约定的单一事实来源，至少写清应用清单、目录约定、协同阶段、`skill-install/` 和默认 skill。
- 共享文档不要写机器专属绝对路径；绝对路径只放在 `local-env.yaml` / `local-env.example.yaml`。
- 第二步前不要臆造应用清单；如果 `apps` 仍是占位示例，就先让用户补齐。
- 第三步安装前必须先给出计划并获得用户确认，不能默认直接安装。
- 初始化阶段只搭好协同骨架，不要顺手写进具体业务方案、接口设计或功能代码。
- `skill-install/` 是仓级辅助目录，应保留在目标仓根目录，不要塞到 `.codex/` 下面。
- 如果用户已经有现成协调仓，只需要补第二步，就在现有目录上增量生成，不要重置掉用户已有内容。

## Output Expectations

简单请求：

- 直接生成阶段一骨架，或直接完成阶段二文档补齐，或直接输出第三步安装计划
- 明确写出本次采用的默认值和需要用户补充的项

信息不完整但可推进：

- 第一阶段先产出“初始化确认包”，包含目录结构、README 初稿、`local-env.example.yaml` 和 `skill-install/`
- 第二阶段如果仅缺少非关键补充项，可以先按默认值生成，并在结果里显式标注假设
- 第三阶段如果缺少确认或 AI 工具信息，只输出安装计划和下一步建议

## Do Not

- 不要在第一步就默认生成业务方案、接口 Spec、SQL 或任务拆解。
- 不要把本机绝对路径直接写进共享 `README.md` 或 `docs/app-inventory.md`。
- 不要跳过第一步模板，直接手写一套散乱目录。
- 不要在 `cross-app-fullstack-dev` 尚未安装成功时假装已经完成默认引导。
- 不要漏掉根目录 `skill-install/` 的初始化。
- 不要在没有用户确认时直接把 skill 安装进各应用项目。
- 不要要求用户手动复制大段模板；优先直接运行脚本生成。
