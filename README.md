# Personal Skill Hub

面向 AI Agent 的个人 Skill 库。把高频开发任务沉淀成可执行的决策协议：什么时候该做、先看什么、底线是什么、输出要长什么样。

## 这个仓库解决什么问题

- 把稳定的方法论收敛成 `SKILL.md`，减少 Agent 在同类任务上的随机性
- 把细节资料下沉到 `references/`，避免主 Skill 变成难维护的长文档
- 用 `sync-skills-link` 把本仓库的 Skill 同步到 Cursor、Codex、Claude 等 AI 工具目录

## 当前 Skill（14 个）

| Skill | 领域 | 解决的问题 | 适用场景 |
| --- | --- | --- | --- |
| `cross-app-fullstack-dev` | 跨应用全栈 | 跨仓库需求分析、方案、Contract Review、任务编排、联调与修复 | 多应用协同、跨前后端、接口契约、分支检查 |
| `cross-app-fullstack-init-dev` | 跨应用初始化 | 从 0 创建 AI 全栈协调仓、应用清单与 skill 安装计划 | 新建协调仓、`local-env.yaml`、批量装 skill |
| `prd-gen-cross-app-fullstack` | 产品输出 | 多轮交互创作、澄清、评审和定稿 AI 易理解 PRD | PRD 写作、需求澄清、跨应用 PRD 定稿 |
| `backend-cola-dev` | 后端开发 | COLA 多模块 Java 项目的模块落点、接口契约与实现 | 管理端 API、OpenAPI、领域模型、持久化 |
| `backend-cola-init-dev` | 后端初始化 | COLA 风格多模块 Maven 工程脚手架 | 新建 COLA 后端、标准包路径与启动模块 |
| `backend-api-dev` | 后端设计 | Spring Boot / MyBatis-Plus 从设计到实现与验证 | 接口设计、数据库设计、技术方案、质量门禁 |
| `backend-task-pack` | 后端开发 | 从已批准设计文档生成执行任务包 | 任务拆解、验证矩阵、研发交接 |
| `frontend-vue-dev` | 前端开发 | Vue 3 页面、接口、路由、状态管理与排障 | 查询页、表格页、弹窗、权限、接口封装 |
| `frontend-vue-init-dev` | 前端初始化 | Vue 3 + Vite 项目脚手架与基线选型 | 新建 Vue 项目、Router/Pinia/Element Plus |
| `python-fastapi-dev` | 后端开发 | FastAPI 分层、配置、测试与部署安全 | Python API、ORM、健康检查、外部客户端 |
| `api-test-dev` | 后端测试 | API 测试设计、判责与 YAML 场景 | 用例分层、自动化 case、回归验证 |
| `backend-bugfix-dev` | 后端排障 | 缺陷排查、根因定位与修复闭环 | 测试失败、接口报错、线上问题 |
| `backend-code-review-dev` | 后端审查 | 代码审查与上线风险评估 | CR、自审、变更检查、review 报告 |
| `release-checklist` | 发布 | 基于分支变更生成发布 checklist | 发版检查、脚本同步、上线风险梳理 |

补充说明：

- 版本、描述等事实项以各 Skill 自己的 `SKILL.md` 头信息为准，README 只做汇总
- 跨应用场景下如何选 Skill，见 [docs/skill-routing-overview.md](docs/skill-routing-overview.md)
- 同步脚本详细参数，见 [docs/sync-skills-link.md](docs/sync-skills-link.md)

## 目录约定

```text
personal-skill-hub/
├── <skill-name>/
│   ├── SKILL.md         # 主入口：任务判断、底线规则、引用策略
│   ├── references/      # 按需读取的参考资料
│   ├── scripts/         # 可复用脚本（可选）
│   └── agents/          # Agent 元数据（可选）
├── skill-install/       # 协调仓级 skill 安装辅助
├── docs/                # 仓库级说明文档
├── sync-skills-link.ps1 # Windows 同步脚本
├── sync-skills-link.sh  # macOS / Linux 同步脚本
└── README.md            # 仓库说明（本文件）
```

设计约束：

- `SKILL.md` 只保留决策逻辑和最小必要规则，不承载所有细节
- 项目特有材料放到 `references/`，按需读取，不预加载全部内容
- 一个一级目录只有在包含 `SKILL.md` 时，才会被同步脚本视为可同步 Skill

## 怎么用

### 第一步：同步 Skill 到 AI 工具

先把本仓库 Skill 同步到目标项目或全局目录，再在对应工具里通过技能名或自然语言触发。

```powershell
cd D:\workSpace\personal-skill-hub

# Cursor 项目
.\sync-skills-link.ps1 -Ai cursor -Project D:\workSpace\<your-project>

# Codex 项目
.\sync-skills-link.ps1 -Ai codex -Project D:\workSpace\<your-coordination-repo>

# Codex 全局
.\sync-skills-link.ps1 -Ai codex -Global

# 预演（不实际改动）
.\sync-skills-link.ps1 -Ai cursor -Project D:\workSpace\<your-project> -DryRun
```

macOS / Linux 使用 `./sync-skills-link.sh`，参数含义一致。

### 第二步：在 AI 工具里触发

同步完成后，在对话中直接描述任务，或点名 Skill 名称。例如：

- 「用 cross-app-fullstack-dev 分析这个跨前后端需求」
- 「按 backend-cola-dev 在这个 COLA 项目里加接口」
- 「用 frontend-vue-dev 做查询页和弹窗表单」

### 第三步：跨应用协调仓（可选）

如果涉及多个仓库，建议先初始化协调仓：

1. 用 `cross-app-fullstack-init-dev` 生成协调仓骨架和 `local-env.yaml`
2. 在协调仓里安装 `cross-app-fullstack-dev`
3. 按 `references/skill-routing.md` 把具体实现交给各应用 Skill

完整上手流程见 [docs/getting-started.md](docs/getting-started.md)。

## 同步脚本的关键行为

- 只同步当前目录下包含 `SKILL.md` 的一级目录
- 默认跳过 `.system`、`.git` 等内部目录
- 目标目录不存在时自动创建
- 已有同名内容默认跳过，显式传 `-Force` 才替换
- `-Prune` 会清理失效或漂移的旧链接，然后继续同步

## 维护原则

1. **个人主库是唯一真相源**：踩坑 → 改 skill → 保存 → 同步到项目
2. **不写敏感信息**：内网地址、真实租户、专有项目名放到本机 `local-env.yaml`，不进 Skill 正文
3. **长规则进 Skill，短 Prompt 填变量**

## Git

远程仓库：https://github.com/Simple32115/personal-skill-hub（Private）

```powershell
cd D:\workSpace\personal-skill-hub
git add .
git commit -m "你的提交说明"
git push
```
