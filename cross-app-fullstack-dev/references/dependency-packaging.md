# 跨应用制品、契约打包与引用规范

## 使用场景

当两个或多个应用之间存在代码、SDK、schema、镜像或配置制品依赖时使用本规范，例如：

- A 服务提供 client、DTO、枚举、OpenAPI SDK，B 服务需要引用。
- A 服务提供 npm/Python/Go/NuGet 包，B 应用需要消费新 API。
- A 服务发布 proto、AsyncAPI、JSON Schema、OpenAPI，B 应用生成或校验客户端。
- A 服务或任务需要先产出 Docker 镜像、配置包或低代码配置，再由下游联调。
- 实现顺序要求先在生产方生成开发版本，再让消费方编译、测试和联调。

如果只是远程调用且没有代码级依赖，优先通过契约、样例响应、事件样例、Mock 或 Stub 协同，不强行打包。

## 基本原则

- 先确认依赖方向：谁生产制品，谁消费制品。
- 先确认项目已有契约或 client 模块；优先复用现有模块，不新增随意公共包。
- 开发阶段使用对应生态的开发版本，不覆盖正式 release 版本。
- 消费方只引用必要制品，不复制生产方源码，不手写重复 DTO/schema。
- 打包引用策略必须写入 `05-implementation-readiness.md`，实际执行结果写入后端开发记录。
- 如果打包版本影响多个消费方，统一版本号，并记录所有消费方。

## 版本号规则

优先级：

1. 如果需求、PRD、分支已有开发版本号，优先使用该版本派生开发版本，例如 `<version>-SNAPSHOT`、`<version>-alpha.<n>`、`<version>-dev.<n>`。
2. 如果生产方项目已有当前开发版本，沿用项目版本。
3. 如果没有版本信息，使用当前模块下一开发版本，并在实施确认包中标记为假设，等待用户确认。

不要使用日期时间戳替代已有稳定版本号。

## Maven / Java 推荐流程

### 1. 生产方

确认模块：

- `client`
- `client-openapi`
- `api`
- `common`
- 其他已存在的可复用契约模块

建议命令：

```bash
mvn -q -DskipTests install
```

多模块项目可缩小范围：

```bash
mvn -q -pl <module> -am -DskipTests install
```

执行前检查：

- `pom.xml` 当前版本是否为 `SNAPSHOT`。
- 生产方是否只暴露必要 DTO、枚举、client 或 API。
- 是否误把业务实现模块当成公共依赖。

### 2. 消费方

在消费方 `pom.xml` 引用生产方 `SNAPSHOT` 版本。

记录内容：

- groupId / artifactId / version。
- 引用模块。
- 依赖用途。
- 是否仅开发期需要。
- 后续 release 前是否需要切换正式版本。

建议验证：

```bash
mvn -q -DskipTests compile
```

若消费方是多模块项目：

```bash
mvn -q -pl <consumer-module> -am -DskipTests compile
```

## npm / pnpm / yarn 推荐流程

适用于 TypeScript/JavaScript SDK、组件库、类型包或前端共享包。

生产方优先使用项目已有发布或本地链接方式：

```bash
npm pack
```

或：

```bash
pnpm pack
```

消费方可按项目约定使用：

- 本地 tarball 安装。
- workspace 引用。
- `npm link` / `pnpm link`，仅限本地短期联调。
- prerelease 版本，例如 `1.2.3-alpha.0`、`1.2.3-dev.0`。

验证至少执行消费方类型检查、构建或测试命令。

## Python 推荐流程

适用于 Python SDK、公共库或数据任务包。

生产方优先使用项目已有构建方式，例如：

```bash
python -m build
```

消费方按项目约定引用 wheel、editable install 或私有源 prerelease 版本。验证至少执行：

- `pip install <wheel>`
- 项目测试命令
- 关键 import 或类型检查

## Go 推荐流程

适用于 Go module 依赖。

开发期可使用 `replace` 指向本地模块，或使用 prerelease tag。必须记录：

- module path
- replace 路径或 tag
- 回退方式

验证至少执行：

```bash
go test ./...
```

## NuGet / .NET 推荐流程

适用于 .NET client、SDK 或共享库。

开发期使用 prerelease 版本，例如 `1.2.3-alpha.1`，或本地包源。必须记录：

- package id
- version
- local source
- restore/build/test 命令

## Docker / 镜像制品推荐流程

适用于服务以镜像作为联调制品的场景。

开发期使用明确 tag，例如 `<feature-slug>-dev`、`<version>-dev`，不要覆盖 `latest` 或正式 tag。

记录：

- image name/tag
- build command
- runtime env/profile
- exposed ports
- rollback tag

## Schema / SDK 生成物推荐流程

适用于 OpenAPI、AsyncAPI、proto、JSON Schema、GraphQL schema。

流程：

1. 先更新并审查源契约。
2. 使用项目已有生成命令，不临时引入新生成框架。
3. 记录生成命令、输出目录、消费方引用方式。
4. 消费方必须执行编译、类型检查或契约测试。

## OpenAPI / SDK 生成流程

如果项目已有 OpenAPI client 生成机制：

1. 先在提供方更新接口契约。
2. 运行项目已有生成命令。
3. 把生成产物作为 client 包或前端 API 类型输入。
4. 在消费方引用生成后的包或提交生成后的客户端代码。

不要在没有项目约定时临时引入新的生成框架。

## 前端引用后端契约

前端通常不直接引用 Java 包。优先使用：

- 已确认契约 schema。
- 后端样例响应。
- Mock JSON。
- 项目已有 OpenAPI/Swagger 类型生成。

如果前端项目已有 npm SDK 或类型包：

1. 确认生产方。
2. 使用开发版本，例如 `0.0.0-snapshot` 或项目既有 prerelease 规则。
3. 记录 npm 包名、版本、安装方式和回退方式。

## 实施确认包中必须记录

| 字段 | 说明 |
| --- | --- |
| 生产方应用 | 提供包、SDK、schema、镜像或配置的应用 |
| 生产方模块 | client/api/common/openapi/proto/schema/image 等 |
| 消费方应用 | 引用或消费制品的应用 |
| 消费方模块 | 引用位置 |
| 依赖类型 | Maven Jar / npm package / Python wheel / Go module / NuGet / Docker image / OpenAPI SDK / proto / schema / 仅契约 |
| 开发版本 | 对应生态的开发版本，例如 `x.y.z-SNAPSHOT`、`x.y.z-alpha.0`、dev tag |
| 打包命令 | 生产方命令 |
| 验证命令 | 消费方编译或测试命令 |
| 回退方式 | 如何恢复到正式版本或移除临时引用 |

## 常见风险

- 消费方引用了生产方实现模块，导致领域边界反向泄漏。
- 生产方开发版本覆盖正式版本认知，例如覆盖 release、`latest` 或稳定 tag。
- 只更新 DTO/schema 未更新契约文档，消费方和 Contract Review 仍看到旧契约。
- 多个消费方引用不同开发版本，联调结果不可复现。
- 只在本地缓存验证，未记录后续 CI 如何取得同版本制品。

## 回填要求

只要依赖包版本、模块、引用方向、生成方式或验证命令变化，必须同步回填：

- `02-solution-design.md`
- `03-contract-review.md`，如果契约受影响
- `05-implementation-readiness.md`
- `06-producer-code-change.md`
- `08-test-validation.md`，如果验证命令受影响
## Java Backend Feign Client Rule Addendum (2026-05-08)

- 当后端应用 B 调用后端应用 A 时，A 是契约生产方，必须发布可复用的 `client` Maven 制品，其中包含 Feign 接口以及请求/响应 DTO 和枚举。
- B 必须引用 A 的 `client` 制品，并通过 Feign 或项目既有 RPC 客户端封装调用 A。B 不得复制 A 的请求/响应结构、手写重复 DTO，或手动重建 A 的 API 结构。
- A 的 `client` 制品应通过 Spring Boot 自动配置（`AutoConfiguration.imports` + `@EnableFeignClients(clients=...)`）自行注册 Feign 客户端。B 应只需要增加依赖并注入接口，类似 Dubbo/HSF 的消费方接口注册方式。
- Maven 依赖版本应集中在各应用根 POM 的 `dependencyManagement` 中；子模块应省略已托管依赖的版本。
- 跨应用 jar 版本必须使用专用版本属性，例如 `<product-select-analysis.version>...</product-select-analysis.version>`，不要使用消费方应用自身的 `${project.version}`。
- 协调文档、阶段记录、README 更新、设计说明和交付总结默认使用中文；仅代码标识符、命令、路径、依赖坐标和不可避免的协议术语按需保留英文。
- B 应将导入的客户端封装在自身 `domain` 网关和 `infrastructure` 适配器之后，使业务编排仍依赖本地领域抽象。
- 开发期 mock/stub 数据必须放在外部 JSON/resources 或数据库种子数据中，并通过 `mode=mock|formal` 这类显式配置选择；Java service/controller/gateway 方法不得硬编码 mock 业务数据集。
- 任何会影响用户可见输出的 mock/stub 路径都必须暴露 `MOCK_ALERT` / `sampleData=true`，并在阶段文档中标记为阻塞生产上线，除非用户明确接受。
