# 子 Skill 路由建议

## 使用原则

先用 `$cross-app-fullstack-dev` 做跨应用范围判断、技术栈画像、职责拆分、依赖拓扑、产物编排和仓库分支校验，再把每个应用的具体实现交给更专门的 skill。
默认协同顺序由依赖图决定：契约/制品生产方先定义可消费内容，消费方可基于契约、Mock、Stub 或开发制品接入；无依赖应用可并行。
如果还没拿到用户对契约 schema、制品依赖和改动范围的明确确认，先停在“实施确认 / 编码准备”阶段，不把子 skill 直接推进到代码落地。
如果需求涉及数据库变更，还要先把 SQL 文件准备好并确认，再把任务交给后端 skill 编码。跨应用或跨数据库 SQL 必须先按应用/数据库分段，不能让后端子 skill 接收无边界混合 SQL。
Contract Review、阻断性自查、测试分层、制品依赖打包和缺陷修复闭环由 `$cross-app-fullstack-dev` 负责编排门禁。

## 强制路由门禁

- 方案阶段必须为每个受影响应用明确：推荐 skill、实际命中 skill、skill 路径、是否已读取、关键规范摘要。
- 编码阶段必须先读取命中的应用 skill 及其必要 references，再落代码；不得只凭跨应用协调 skill 自行决定目录、ORM、组件、契约或测试风格。
- 开发记录必须回填采用的应用 skill、关键规范、自查结果和验证命令。
- 如果应用没有匹配 skill，才允许 fallback；fallback 必须写清未命中原因、读取过的 README / 构建配置 / 既有目录风格，以及最小改动策略。
- 使用子 agent 时，交接包必须要求子 agent 读取并遵守命中的应用 skill；子 agent 不能作为跳过应用 skill 的替代方案。
- 代码审查阶段必须检查实际改动是否遵守命中的应用 skill；违反时先回到对应应用开发阶段整改。

## 路由表

| 场景 | 优先 skill | 用法说明 |
| --- | --- | --- |
| Vue 3 前端页面、表格、弹窗、接口接入、路由权限 | `$frontend-vue-dev` | 适用于 `<vite-admin-web>`、`<vue-cli-admin-web>` 等前端项目 |
| 新初始化 Vue 前端工程、团队前端基线、从模板创建前端项目 | `$team-frontend-template` | 使用仓库内 `fe-temp-skills/team-frontend-template-cursor-skill/skills/team-frontend-template`，禁止默认用 create-vite/create-vue 替代团队模板 |
| 现有前端项目补测试环境 | `$fe-tdd-workflow-init` | 先补齐 Vitest 等基础设施，再生成用例 |
| 前端单元测试与 TDD | `$fe-tdd-workflow` | 用于页面、组件、store、工具函数测试 |
| COLA 多模块 Java 后端 | `$backend-cola-dev` | 优先用于 `<cola-backend-app>` 这类 `adapter/app/domain/infrastructure` 结构 |
| 通用 Spring Boot / MyBatis-Plus 后端 | `$backend-api-dev` | 适用于管理后端、普通接口开发、数据库设计，以及设计基线、接口契约审查和后端质量门禁 |
| Python / FastAPI 后端服务 | `$python-fastapi-dev` | 适用于 FastAPI、Pydantic Settings、pytest、健康检查、外部客户端和配置治理等 Python 后端应用 |
| Python + Scrapy 分布式爬虫系统、爬虫平台、中间件、任务分发、数据管道、代理策略、监控告警 | `$distributed-spider-dev` | 使用仓库内 `distributed-spider-dev`，适用于 Scrapy + Redis + MongoDB 等爬虫项目 |
| 后端代码审查 | `$backend-api-dev` 或 `$backend-cola-dev` | 按目标项目类型做后端 diff、自审、风险扫描和 review 报告输出 |
| 后端问题排查 / 修复 | `$backend-api-dev` 或 `$backend-cola-dev` | 用于测试失败定位、接口报错、日志排查、根因定位和修复闭环 |
| 后端 API 测试 | `$api-test-dev` | 设计验证层级、YAML 场景、接口判责和回归用例 |
| MQ/事件、批处理、低代码、移动端、Node/Go/.NET 等无专用 skill 应用 | `$cross-app-fullstack-dev` fallback | 先读 README 和构建配置，识别技术栈与命令，按项目本地约定最小改动 |
| 跨应用制品打包 | `$cross-app-fullstack-dev` + 对应应用 skill/fallback | 先由本 skill 确认依赖方向、制品类型和开发版本策略，再交给应用 skill 落地 |
| 发布清单 / 上线检查 | `$cross-app-fullstack-dev` | 当前没有独立发布 skill 时，在收尾阶段梳理上线动作、监控告警、灰度与回滚 |
| 商场结算领域跨应用影响分析 | `$settle-cross-app-solution` | 需求明显属于 settle 域时先补充使用 |

## 推荐交接格式

给子 skill 的交接说明至少包含：

1. 当前应用名与本地路径
2. 当前分支
3. 本应用承担的职责
4. 对应阶段产物路径
5. 依赖哪些上游应用或接口
6. 验证目标
7. 已确认的契约 schema 与范围边界
8. 是否已获准进入编码
9. SQL 文件路径与执行说明
10. 当前交互契约是否已通过 Contract Review
11. 制品生产方、消费方、制品类型、开发版本和打包验证命令
12. 如果 SQL 跨应用或跨库，提供每段 SQL 的应用、数据库、执行顺序和分隔标记
13. 应用技术栈画像；如果无专用 skill，提供 fallback 依据和项目命令
14. 命中的应用 skill 名称、路径和必须遵守的关键规范
15. 如果使用子 agent，明确要求其先读取应用 skill，不得自行发散实现

## 常见组合

### 跨前后端新功能

1. `$cross-app-fullstack-dev`：产出 PRD、需求、技术栈画像、系统拓扑、方案、任务拆分
2. `$cross-app-fullstack-dev`：补实施确认包和 SQL 文件并等待用户确认
3. `$cross-app-fullstack-dev`：执行 Contract Review，并确认依赖拓扑、Mock/Stub、制品打包和消费方引用策略
4. `$backend-cola-dev` / `$backend-api-dev` / fallback：实现契约生产方并提供接口、事件、SDK、schema、Mock 或开发制品
5. `$frontend-vue-dev` / fallback：实现消费方并完成契约接入
6. `$cross-app-fullstack-dev`：按最小联调拓扑汇总联调
7. `$fe-tdd-workflow` + `$api-test-dev`：补测试
8. `$backend-api-dev` / `$backend-cola-dev`：按应用类型做代码审查和必要修复
9. `$cross-app-fullstack-dev`：汇总开发、审查、测试产物

### 测试或联调暴露后端问题

1. `$api-test-dev`：确认失败属于 case 还是服务端问题
2. `$backend-api-dev` / `$backend-cola-dev`：做根因定位、修复与回归
3. `$backend-api-dev` / `$backend-cola-dev`：补做修复后的后端风险审查
4. `$cross-app-fullstack-dev`：如果契约受影响，重新执行 Contract Review；如果需要上线，补齐发布影响

### 结算域需求

1. `$cross-app-fullstack-dev`
2. `$settle-cross-app-solution`
3. 各应用子 skill

### 只有方案、暂不编码

1. `$cross-app-fullstack-dev`
2. 需要 settle 域补充时加 `$settle-cross-app-solution`

不进入代码、测试阶段。
