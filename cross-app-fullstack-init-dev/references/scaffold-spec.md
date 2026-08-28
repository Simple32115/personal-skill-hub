# 脚手架说明

## 第一阶段产物

第一阶段会生成以下协调仓基础产物：

| 路径 | 用途 |
| --- | --- |
| `README.md` | Draft overview that explains the repo purpose and says stage 2 is still pending |
| `local-env.example.yaml` | 供用户补齐应用清单和本地路径的配置模板 |
| `skill-install/` | Repo-level helper directory for batch installing preferred skills into app repos |
| `.codex/AGENTS.md` | Temporary guidance that keeps the repo in initialization mode |
| `.gitignore` | Ignores `local-env.yaml` and common IDE/log files |
| `prd/`, `development/`, `docs/`, `tests/`, `fixes/` | Shared coordination output directories |

## 第二阶段产物

第二阶段读取补齐后的配置，并更新以下内容：

| 路径 | 用途 |
| --- | --- |
| `README.md` | Final shared entrypoint for cross-app coordination |
| `docs/app-inventory.md` | Expanded app responsibilities and recommended skills |
| `skill-install/` | Batch skill installer scripts and usage docs kept at the repo root |
| `.codex/AGENTS.md` | Permanent guidance that points future work to `cross-app-fullstack-dev` |
| `.codex/skills/cross-app-fullstack-dev/` | Default installed coordination skill |

## 第三阶段产物

第三阶段默认不新增共享 markdown 文档，主要产出：

| 路径 | 用途 |
| --- | --- |
| `.codex/tmp/skill-install.generated.yaml` | Temporary generated installer config derived from `apps` and scan results |
| App project client skill directories | Actual installed skills after user confirmation |

## 配置结构

脚本期望的 YAML 结构如下：

```yaml
workspace_name: mall-settlement-collab
workspace_display_name: 商场结算协同仓
workspace_goal: 协调多应用仓的需求、方案、实施确认、测试与评审
owner: Data Team

doc_dirs:
  prd: prd
  development: development
  docs: docs
  tests: tests
  fixes: fixes

scan:
  enabled: true
  common_roots:
    - <JAVA_WORKSPACE>

skill:
  skill_repo:
    local_path: <SKILL_REPO_PATH>
    git_url: ""

apps:
  - key: <vite-admin-web>
    display_name: Easy Settle Web
    kind: frontend-vue
    repo_name: <vite-admin-web>
    local_path: <JAVA_WORKSPACE>/<vite-admin-web>
    default_branch: master
    preferred_skill: frontend-vue-dev
    responsibilities:
      - 页面开发
      - 接口联调
    notes: 按实际情况补充
```

## 配置规则

- `apps` must be a non-empty list in stage 2
- `apps[*].key`, `apps[*].repo_name`, and `apps[*].local_path` are required in stage 2
- `doc_dirs` is optional; omitted keys fall back to defaults
- `scan.common_roots` is optional but recommended for stage 3 repo discovery
- `skill.skill_repo.local_path` is optional but recommended for stage 3 local install source
- `local_path` is validated and may be printed in script output, but it must not be copied into shared markdown files

## 渲染规则

- Shared markdown should use logical app names, repo names, and preferred skills
- Shared markdown should not include machine-specific absolute paths
- If `preferred_skill` is missing, stage 3 may infer a recommendation from `kind` or repo structure
- If `responsibilities` is empty, render a reminder that the app scope still needs refinement
