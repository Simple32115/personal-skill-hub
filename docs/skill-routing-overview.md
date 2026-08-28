# Skill 路由概览

跨应用或多技术栈任务时，先用 `cross-app-fullstack-dev` 做编排，再把具体实现交给专门 Skill。

完整路由表、交接格式和常见组合见：

`cross-app-fullstack-dev/references/skill-routing.md`

## 快速对照

| 场景 | 优先 Skill |
| --- | --- |
| 跨应用需求、方案、Contract Review、联调编排 | `cross-app-fullstack-dev` |
| 新建 AI 全栈协调仓 | `cross-app-fullstack-init-dev` |
| 跨应用 PRD 写作与定稿 | `prd-gen-cross-app-fullstack` |
| Vue 3 页面、表格、弹窗、接口 | `frontend-vue-dev` |
| 新建 Vue 3 项目 | `frontend-vue-init-dev` |
| COLA 多模块 Java 后端 | `backend-cola-dev` |
| 新建 COLA 后端工程 | `backend-cola-init-dev` |
| Spring Boot / MyBatis-Plus 后端 | `backend-api-dev` |
| 从设计文档拆执行任务包 | `backend-task-pack` |
| Python / FastAPI 后端 | `python-fastapi-dev` |
| API 测试与 YAML case | `api-test-dev` |
| 后端 bug 排查与修复 | `backend-bugfix-dev` |
| 后端代码审查 | `backend-code-review-dev` |
| 发布 checklist | `release-checklist` |

## 使用顺序（跨应用新功能）

1. `prd-gen-cross-app-fullstack` 或 `cross-app-fullstack-dev`：澄清需求、产出 PRD
2. `cross-app-fullstack-dev`：系统拓扑、方案、任务拆分、Contract Review
3. `backend-*` / `frontend-*` / `python-fastapi-dev`：各应用实现
4. `api-test-dev` + 应用 Skill：测试与审查
5. `release-checklist`：上线前检查

## 原则

- 协调 Skill 负责门禁和编排，不替代应用 Skill 的编码规范
- 编码前必须先读取命中的应用 Skill 及其 references
- 无匹配 Skill 时才 fallback，并写明依据
