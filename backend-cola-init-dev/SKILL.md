---
name: backend-cola-init-dev
author: Garret Huang
version: 1.0.0
description: 为基于阿里 COLA 分层思想的 Java 服务端新项目提供初始化脚手架、模块骨架与生成指引。用于从 0 到 1 创建采用 `adapter / adapter-backend / client / client-openapi / app / domain / infrastructure / start` 结构的新仓库，或需要批量生成 COLA 风格多模块 Maven 工程、标准包路径、基础示例代码、启动模块和可选 OpenAPI/后台管理模块时使用。默认约定基础包名以 `com.data1` 开头，并按用户当前使用的 AI Coding 工具初始化 `backend-cola-dev` skill 供后续后端开发继续复用。
---

# Backend COLA Init Dev

## Overview

先把“新项目初始化”拆成两件事：一是确认脚手架输入，二是稳定地产出可编译、可继续扩展的多模块骨架。这个 skill 不假设目标仓库已经存在业务代码，重点是帮助另一个 AI Coding 助手快速生成一个结构清晰、后续容易继续开发的 COLA 风格后端项目。

## Read References

始终先读：

| File | 作用 |
| --- | --- |
| [references/bootstrap-playbook.md](references/bootstrap-playbook.md) | 初始化流程、默认决策、确认包与交付规则 |
| [references/scaffold-spec.md](references/scaffold-spec.md) | 脚手架生成的模块、示例代码、脚本参数与可选模块说明 |

## Workflow

1. 先确认初始化输入。
2. 再判断是“只出方案”还是“直接生成代码”。
3. 直接生成代码时，优先运行 `scripts/render_cola_scaffold.py`，不要手写整套样板。
4. 生成后补充项目特有依赖、配置和业务域，再做一次最小验证。

## Required Inputs

缺信息时优先补齐下面几项；若用户没给全，按最保守的默认值补足并在结果里说明假设：

- `project_name`：根工程名，例如 `order-center`
- `module_prefix`：模块前缀，例如 `order`
- `base_package`：基础包名，例如 `com.data1.order`。若用户未指定，默认按 `com.data1.<module_prefix>` 推导；若用户指定了其他前缀，先提醒并改回 `com.data1` 体系
- 是否需要 `adapter-backend`
- 是否需要 `client-openapi`

可选输入：

- `group_id`，默认等于 `base_package`
- `java_version`，默认 `17`
- `spring_boot_version`，默认 `3.2.4`
- `project_version`，默认 `1.0.0-SNAPSHOT`
- `application_class`，默认由 `module_prefix` 推导
- `ai_tool`：用户当前使用的 AI Coding 工具，支持 `codex`、`cursor`、`claude-code`、`antigravity`；若用户没说，优先按当前会话工具推断，并在交付说明中标注

## Generation Rules

- 默认生成最小可工作的模块集合：`adapter / client / app / domain / infrastructure / start`
- 只有当用户明确需要后台管理入口时，才加 `adapter-backend`
- 只有当用户明确需要第三方开放接口契约时，才加 `client-openapi` 及对应示例入口
- 默认按 `ai_tool` 把 `backend-cola-dev` skill 初始化到目标项目对应目录，方便新项目继续沿用 COLA 后端开发约定；只有用户明确要求跳过时才不初始化
- 目标目录映射：`codex -> .agents/skills/backend-cola-dev`，`claude-code -> .claude/skills/backend-cola-dev`，`cursor -> .cursor/skills/backend-cola-dev` 与 `.agents/skills/backend-cola-dev`，`antigravity -> .agents/skills/backend-cola-dev`（若已有 `.agent/skills` 且无 `.agents/skills`，兼容写入 `.agent/skills`）
- 默认只生成”健康检查”级别的贯通样例，用来证明分层和依赖关系正确；不要在初始化阶段臆造业务领域
- 默认按 `<cola-backend-app>` 的 Logback 配置体系生成日志配置（`logback-spring.xml` + 5 个子配置），包含 traceId/spanId 全链路追踪格式和多 profile 日志级别
- POJO 类默认使用 Lombok（`@Data`、`@NoArgsConstructor`、`@AllArgsConstructor`），减少样板代码
- 默认引入 JDBC 依赖和 p6spy 数据库配置，启动类排除 `DataSourceAutoConfiguration`；dev profile 通过 `@Profile(“dev”)` 的 `DevDataSourceConfig` 激活数据库连接
- 生成的是 COLA 风格分层骨架，不强绑定某个公司私有 parent、BOM 或中间件栈；若用户仓库已有统一 parent/BOM，生成后再替换

## Run The Scaffold Script

直接生成项目时，运行：

```bash
py -3 scripts/render_cola_scaffold.py ^
  --output-dir <target-dir> ^
  --project-name <project-name> ^
  --module-prefix <module-prefix> ^
  [--base-package <base-package>] ^
  [--group-id <group-id>] ^
  [--java-version 17] ^
  [--spring-boot-version 3.2.4] ^
  [--version 1.0.0-SNAPSHOT] ^
  [--ai-tool codex|cursor|claude-code|antigravity] ^
  [--with-backend] ^
  [--with-openapi] ^
  [--skip-backend-cola-skill]
```

脚本会：

- 生成根 `pom.xml` 与多模块子工程
- 写入基础启动类和 `application.yaml`
- 按 `<cola-backend-app>` 风格生成 Logback 日志配置（`logback-spring.xml` + application/controller/colaCatch/httpclient/p6spy 子配置）
- 生成一条从 `adapter -> app -> domain -> infrastructure` 贯通的健康检查示例
- 根据 `--ai-tool` 在目标项目下初始化对应 AI Coding 工具的 `backend-cola-dev` skill 目录
- 按选项补齐 `adapter-backend` 与 `client-openapi`

## Output Expectations

简单请求：

- 直接生成脚手架
- 明确列出实际采用的默认值和可选模块

信息不完整但可以推进：

- 先给一个“初始化确认包”，至少写清 `project_name`、`module_prefix`、`base_package`、可选模块选择、输出目录
- 再继续生成代码

复杂请求：

- 先生成骨架
- 再按用户指定的业务域继续补首批 `client/app/domain/infrastructure/adapter` 代码

## After Generation

- 检查根工程与模块命名是否符合团队约定
- 检查基础包名是否仍保持 `com.data1` 前缀
- 若团队有统一 parent/BOM、COLA 组件版本、代码规范插件、数据库组件，补到根 `pom.xml`
- 确认 `backend-cola-dev` 已按当前 AI Coding 工具安装到目标项目对应 skill 目录，后续新需求默认走这个 skill
- 若项目需要 MyBatis-Plus、OpenFeign、Redis、Mongo、MQ、Camunda 等，再按实际技术栈扩展，不要在初始化阶段全部塞满
- 如果用户要求“基于现有公司脚手架”，优先迁移已有 parent 和基础依赖，而不是坚持这个 skill 的默认模板

## Do Not

- 不要在用户只想“初始化项目”时直接臆造完整业务领域模型
- 不要把 `controller/service/mapper/entity` 单模块平铺结构冒充 COLA 多模块工程
- 不要默认引入一大批中间件依赖、数据库脚本和环境配置
- 不要跳过 `client` 和 `domain`，直接让 `adapter` 依赖 `infrastructure`
- 不要生成非 `com.data1` 前缀的基础包名，除非用户明确要求偏离团队约定
- 不要在未确认 `base_package` 与模块前缀前一次性生成大量代码
