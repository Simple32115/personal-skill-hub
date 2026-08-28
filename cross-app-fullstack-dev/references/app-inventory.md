# 应用清单与职责边界

## 使用方式

先读当前工作区根目录 `README.md`，把 README 中明确提到的应用列成清单；再用本文件补齐已知系统的示例路径、职责边界和建议 skill。若 README 与本文件冲突，优先以 README 和用户最新说明为准。

建议至少整理这几个字段：

| 字段 | 说明 |
| --- | --- |
| 逻辑应用名 | 需求讨论时使用的名字 |
| 仓库目录名 | 本地目录名；若不同于逻辑名，必须明确写出 |
| 角色 | SaaS 前端 / SaaS 后端 / 管理前端 / 管理后端 / 移动端 / 批处理 / 消费者 / SDK / 低代码 / 数据任务 / 爬虫系统 / 协调仓库 |
| 主要职责 | 该应用真正该承担的边界 |
| 技术栈 | 语言、框架、包管理、构建命令、测试命令、运行方式 |
| 交互方式 | REST / GraphQL / RPC / MQ / WebSocket / 文件 / SDK / 共享数据库 / 定时任务 / Webhook / 配置 |
| 本地路径 | 已确认路径或候选路径 |
| 当前分支 | 通过 git 扫描出的结果 |
| 建议 skill/fallback | 方案、编码、测试时优先参考的 skill；无专用 skill 时写 fallback |

## 当前已知应用

### personal-skill-hub

- 角色：协调仓库 / skill 仓库
- 仓库目录名：`personal-skill-hub`
- 主要职责：
  - 存放复用 skill
  - 存放跨应用流程规范
  - 作为方案和阶段产物的协调入口
- 约束：
  - 它通常不是业务代码主落点
  - 如果只是协调多个业务仓库，不要把业务实现写回这个仓库

### <vite-admin-web>

- 角色：SaaS 前端应用
- 仓库目录名：`<vite-admin-web>`
- 候选仓库目录：`<vite-admin-web>`；本地绝对路径由 `local-env.yaml` 映射
- 主要职责：
  - 租户侧业务页面
  - 列表、表单、详情、流程操作
  - 调用 SaaS 后端业务接口
- 建议 skill：
  - `$frontend-vue-dev`
  - `$fe-tdd-workflow-init`
  - `$fe-tdd-workflow`

### <cola-backend-app>

- 角色：SaaS 服务端应用
- 仓库目录名：`<cola-backend-app>`
- 候选仓库目录：`<cola-backend-app>`；本地绝对路径由 `local-env.yaml` 映射
- 主要职责：
  - 结算核心业务
  - 状态流转
  - 多租户隔离
  - 核心持久化与领域能力
- 建议 skill：
  - `$backend-cola-dev`
  - `$api-test-dev`

### <vue-cli-admin-web>

- 角色：管理平台前端应用
- 仓库目录名：`<vue-cli-admin-web>`
- 候选仓库目录：`<vue-cli-admin-web>`；本地绝对路径由 `local-env.yaml` 映射
- 主要职责：
  - 管理侧入口
  - 客户开通、权限分配、公共资源管理页面
  - 结算相关页面优先收敛在 `src/views/settle`
- 建议 skill：
  - `$frontend-vue-dev`
  - `$fe-tdd-workflow-init`
  - `$fe-tdd-workflow`

### integration_service

- 角色：管理平台后端应用
- 仓库目录名：`<integration-service>`
- 逻辑应用名：`integration_service`
- 候选仓库目录：`<integration-service>`；本地绝对路径由 `local-env.yaml` 映射
- 主要职责：
  - 管理侧后端入口
  - 开通、权限、公共资源管理入口
  - 与 SaaS 后端协同调用
- 约束：
  - 它通常不是结算核心业务的最终归属
- 建议 skill：
  - `$backend-api-dev`
  - `$api-test-dev`

## 扩展规则

- 如果 README 提到新的应用，把它们补进同一张清单后再做职责拆分，并补齐技术栈画像和交互方式。
- 如果只有逻辑应用名、没有本地路径，先记录候选路径，再运行扫描脚本。
- 如果逻辑应用名与本地目录名不同，后续命令里一律用 `逻辑名=目录名` 形式显式声明。
- 如果新应用没有匹配的专用 skill，先读取该应用 README、构建文件和测试配置，按项目本地约定 fallback。
- Python + Scrapy 爬虫系统默认建议 skill 为 `$distributed-spider-dev`。
- 新初始化 Vue 前端工程默认建议 skill 为 `$team-frontend-template`，不是 `$fe-tdd-workflow-init`。
