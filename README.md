# Personal Skill Hub

个人 Agent Skill 库。从公司 skill 库抽取、去公司化后维护，用于跨应用协同、后端、前端、Python、测试与发布等场景。

## 当前 Skill（14 个）

| 分类 | Skill |
| --- | --- |
| **协同** | `cross-app-fullstack-dev`、`cross-app-fullstack-init-dev`、`prd-gen-cross-app-fullstack` |
| **后端 Java** | `backend-cola-dev`、`backend-cola-init-dev`、`backend-api-dev`、`backend-task-pack` |
| **前端 Vue** | `frontend-vue-dev`、`frontend-vue-init-dev` |
| **Python** | `python-fastapi-dev` |
| **质量与发布** | `api-test-dev`、`backend-bugfix-dev`、`backend-code-review-dev`、`release-checklist` |

## 同步到项目

```powershell
cd D:\workSpace\personal-skill-hub

# Cursor 项目
.\sync-skills-link.ps1 -Ai cursor -Project D:\workSpace\<your-project>

# Codex 项目
.\sync-skills-link.ps1 -Ai codex -Project D:\workSpace\<your-coordination-repo>

# 预演
.\sync-skills-link.ps1 -Ai cursor -Project D:\workSpace\<your-project> -DryRun
```

## 维护原则

1. **个人主库是唯一真相源**：踩坑 → 改 skill → 保存
2. **去公司化**：不写内网地址、真实租户、专有项目名；用 `local-env.yaml` 配本机路径
3. **长规则进 Skill，短 Prompt 填变量**

## 占位符说明（去公司化后）

| 占位符 | 含义 |
| --- | --- |
| `<SKILL_REPO_PATH>` | 本 skill 库在本机的路径 |
| `<coordination-repo>` | 跨应用协同仓 |
| `<cola-backend-app>` | COLA 多模块 Java 后端示例 |
| `<vite-admin-web>` | Vite + Pinia 管理端示例 |
| `<vue-cli-admin-web>` | Vue CLI + Vuex 管理端示例 |

## Git

暂未初始化。需要时：

```powershell
cd D:\workSpace\personal-skill-hub
git init
git add .
git commit -m "init personal skill hub"
```
