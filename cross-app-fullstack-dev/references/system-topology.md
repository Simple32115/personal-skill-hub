# 系统拓扑、技术栈画像与执行编排

## 目标

面向异构多应用系统，先识别“有哪些应用、用什么技术栈、通过什么方式交互、谁依赖谁、哪些可以并行”，再进入方案、契约审查和代码落地。

## 应用技术栈画像

每个受影响应用至少识别以下字段：

| 字段 | 说明 |
| --- | --- |
| 应用 | 逻辑应用名 |
| 仓库 | 仓库目录名 |
| 类型 | Web 前端 / 后端服务 / 移动端 / 小程序 / 批处理 / 消费者 / SDK / 低代码 / 数据任务 / 爬虫系统 |
| 语言 | Java / TypeScript / JavaScript / Python / Go / C# / Kotlin / Dart / 其他 |
| 框架 | Spring Boot / Vue / React / Next.js / FastAPI / Django / Scrapy / Gin / .NET / Flutter / 其他 |
| 包管理 | Maven / Gradle / npm / pnpm / yarn / pip / poetry / go modules / NuGet / 其他 |
| 构建命令 | 项目已有 build/compile 命令 |
| 测试命令 | 项目已有 test 命令 |
| 运行方式 | 本地启动命令、端口、profile、容器方式 |
| 配置来源 | env、yaml、properties、配置中心、低代码配置 |
| 数据存储 | MySQL / PostgreSQL / MongoDB / Redis / ES / 对象存储 / 无 |
| 消息与任务 | MQ topic、队列、定时任务、消费者组 |
| 部署单元 | jar / war / node app / static assets / docker image / serverless / package |
| 推荐 skill | 已匹配 skill；无匹配时写 fallback |

识别优先级：

1. 当前工作区 README 和应用 README。
2. 项目清单文件，例如 `package.json`、`pom.xml`、`build.gradle`、`pyproject.toml`、`requirements.txt`、`go.mod`、`*.csproj`、`Dockerfile`。
3. 目录结构、启动脚本、CI 配置。
4. 用户说明和合理推断。推断必须标记。

## 交互方式矩阵

每条跨应用交互都要记录契约类型，而不是默认都是 HTTP API。

| 类型 | 需要确认的契约 |
| --- | --- |
| REST / HTTP | 方法、路径、请求、响应、错误码、分页、鉴权、幂等 |
| GraphQL | schema、query/mutation、变量、错误格式、权限 |
| RPC / gRPC | proto、service、message、状态码、超时、兼容性 |
| MQ / 事件 | topic、event type、schema、key、幂等、重试、死信、顺序性 |
| WebSocket / SSE | 连接、订阅、消息类型、重连、心跳、权限 |
| 文件交换 | 文件格式、命名、编码、存储位置、生成/消费时机、失败重试 |
| SDK / client 包 | 包名、版本、导出 API、兼容性、发布和回退方式 |
| 数据库共享 | 表/视图、读写边界、事务、锁、迁移、数据所有权 |
| 定时/批处理 | 调度规则、输入输出、幂等、重跑、补偿 |
| 回调/Webhook | 地址、鉴权、签名、重试、去重、状态确认 |
| 低代码/配置 | 配置项、表单字段、流程节点、回滚方式 |

## 依赖图与执行拓扑

方案阶段必须把应用关系整理为依赖图：

| 应用 | 生产内容 | 消费内容 | 上游依赖 | 下游影响 | 可并行性 | Mock/Stub 策略 |
| --- | --- | --- | --- | --- | --- | --- |

编排规则：

- 契约生产方先定义契约，消费方可以基于已确认契约、Mock、Stub 或生成 SDK 并行开发。
- 无直接依赖的应用可以并行推进，但每个应用仍需独立记录分支、改动范围和验证结果。
- 有数据库迁移或共享数据边界的应用，先确认数据所有权和执行顺序。
- 有事件、消息或批处理链路的应用，先确认生产/消费顺序、幂等、重试和补偿。
- 有制品依赖的应用，先生产开发版制品，再让消费方引用和验证。
- 联调阶段以最小闭环为单位，不要求所有应用一次性全部启动。

## 无匹配子 skill 的 fallback

当没有专门 skill 匹配某个应用时：

1. 读取该应用 README、构建文件和测试配置。
2. 识别语言、框架、包管理、构建命令、测试命令、运行方式。
3. 遵循该仓库现有模式，不引入新的框架或目录约定。
4. 只做当前需求需要的最小改动。
5. 在阶段文档中标记“无专用 skill，按项目本地约定执行”。
6. 如果技术栈不明确或运行方式缺失，先停在实施确认包，不直接编码。

## 固定技术栈路由

- 技术栈识别为 Python + Scrapy，且属于分布式爬虫、任务分发、下载中间件、数据管道、代理、监控告警或爬虫问题排查时，使用 `$distributed-spider-dev`，仓库内路径：`distributed-spider-dev`。
- 需求是新初始化 Vue 前端项目、从团队模板起前端工程或团队前端基线时，使用 `$team-frontend-template`，仓库内路径：`fe-temp-skills/team-frontend-template-cursor-skill/skills/team-frontend-template`。
