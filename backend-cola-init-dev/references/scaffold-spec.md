# 脚手架规格说明

## 必备模块

默认生成：

| 模块 | 作用 |
| --- | --- |
| `*-client` | 对内服务接口、DTO |
| `*-app` | 应用编排实现 |
| `*-domain` | 领域抽象与网关接口 |
| `*-infrastructure` | 基础设施实现 |
| `*-adapter` | HTTP 入口 |
| `*-start` | Spring Boot 启动模块 |

除此之外，默认还会初始化：

| AI Coding 工具 | 路径 | 作用 |
| --- | --- |
| `codex` | `.agents/skills/backend-cola-dev` | 将现成的 COLA 后端开发 skill 带入新项目，方便继续做接口、应用层、领域层与基础设施层开发 |
| `claude-code` | `.claude/skills/backend-cola-dev` | 同上 |
| `cursor` | `.cursor/skills/backend-cola-dev` 与 `.agents/skills/backend-cola-dev` | 同时兼容 Cursor 自身目录和 `.agents/skills` 生态 |
| `antigravity` | `.agents/skills/backend-cola-dev` | 若已有 `.agent/skills` 且无 `.agents/skills`，兼容写入旧目录 |

## 可选模块

| 模块 | 何时生成 |
| --- | --- |
| `*-adapter-backend` | 需要后台管理入口、后台任务入口时 |
| `*-client-openapi` | 需要对第三方暴露 OpenAPI 契约时 |

## Lombok 使用约定

脚手架在 `*-client` 模块引入 Lombok（`scope=provided`，版本由 Spring Boot 管理），POJO 类默认使用 `@Data`、`@NoArgsConstructor`、`@AllArgsConstructor` 替代手写 getter/setter 和构造器：

- `HealthCheckDTO.java` 已按此风格生成
- 后续新增 DTO、Cmd、Qry、Request、Response 等数据承载类，优先遵循同一模式

## 数据库配置

脚手架默认在 `*-start` 模块引入 JDBC 相关依赖，并生成 dev 环境专用的数据库启动配置：

| 文件 | 作用 |
| --- | --- |
| `start/config/DevDataSourceConfig.java` | `@Profile("dev")` 的 DataSource Bean，通过 `DataSourceBuilder` 绑定 `spring.datasource.*` |
| `spy.properties` | p6spy SQL 日志格式化与慢 SQL 检测配置 |
| `application-dev.yaml` | 预置 `spring.datasource.driver-class-name`、`url`、`username`、`password` 占位，按实际环境替换 |

启动说明：

- **无 profile / local**：`DataSourceAutoConfiguration` 已排除，不会因缺少数据库配置而启动报错
- **dev profile**（`--spring.profiles.active=dev`）：`DevDataSourceConfig` 激活，读取 `application-dev.yaml` 中的 p6spy 代理 MySQL 连接
- 数据库驱动使用 p6spy 包装（`P6SpyDriver`），SQL 执行日志输出到 `p6spy.log`

## 日志配置

脚手架默认在 `*-start` 模块下生成 Logback 日志配置：

| 文件 | 作用 |
| --- | --- |
| `logback-spring.xml` | 主配置，定义日志路径、格式、全局级别 |
| `logback/application.xml` | 应用日志文件，滚动策略（4 天/500MB/2GB），异步写入 |
| `logback/controller.xml` | Controller 调用日志 |
| `logback/colaCatch.xml` | COLA catch-log 异常日志 |
| `logback/httpclient.xml` | HTTP 客户端调用日志 |
| `logback/p6spy.xml` | p6spy SQL 调试日志 |

- 主配置中使用 `optional="true"` 加载子文件，避免缺少某个子配置时启动报错
- 日志路径为 `${user.home}/${project_name}/logs`
- 日志格式包含 traceId/spanId，方便全链路追踪
- 通过 `springProfile` 区分 local/dev/beta/prod 环境：
  - local/dev：日志级别为 DEBUG，同时输出到控制台和文件
  - beta/prod：日志级别为 INFO，仅输出到文件

## 默认示例代码

脚手架默认生成一个 `health` 示例域，用来证明：

- `adapter` 只依赖 `client`
- `app` 实现 `client` 接口
- `app` 依赖 `domain`
- `infrastructure` 实现 `domain` 网关
- `start` 负责组装并启动

主要文件：

- `client/api/HealthCheckService.java`
- `client/dto/HealthCheckDTO.java`
- `domain/health/gateway/HealthCheckGateway.java`
- `domain/health/model/HealthStatus.java`
- `app/health/HealthCheckServiceImpl.java`
- `infrastructure/health/DefaultHealthCheckGateway.java`
- `adapter/web/HealthCheckController.java`
- `start/<Application>.java`

启用 `client-openapi` 时还会补：

- `client-openapi/response/OpenApiHealthCheckResponse.java`
- `client/openapi/HealthCheckOpenApiService.java`
- `app/openapi/HealthCheckOpenApiServiceImpl.java`
- `adapter/openapi/HealthCheckOpenApiController.java`

启用 `adapter-backend` 时还会补：

- `adapter-backend/backend/controller/BackendHealthController.java`

## 脚本参数

`scripts/render_cola_scaffold.py` 支持：

- `--output-dir`：输出目录，脚本会在该目录下创建根工程
- `--project-name`
- `--module-prefix`
- `--base-package`：可省略，默认 `com.data1.<module_prefix>`
- `--group-id`
- `--version`
- `--java-version`
- `--spring-boot-version`
- `--application-class`
- `--ai-tool`：目标 AI Coding 工具，支持 `codex`、`cursor`、`claude-code`、`claude`、`antigravity`；默认读取环境变量 `AI_CODING_TOOL`，没有则按 `codex`
- `--with-backend`
- `--with-openapi`
- `--skip-backend-cola-skill`
- `--force`

## 生成结果的边界

脚本不会默认生成：

- ORM 配置（MyBatis-Plus、JPA 等）
- 业务域 SQL 文件
- Dockerfile
- CI 配置
- 私有/组织内依赖
- 复杂业务域

数据库相关：

- 已生成 JDBC 依赖和 p6spy 配置，但 **实际连接地址、用户名和密码** 需要按环境替换
- dev 环境的 `application-dev.yaml` 中 datasource 配置为占位值，需要替换为真实数据库信息
- ORM 框架（MyBatis-Plus 等）按实际需求后续引入

这些都应该在初始化骨架稳定后，按真实项目需求继续补。
