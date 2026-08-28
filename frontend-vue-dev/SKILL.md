---
name: frontend-vue-dev
author: Garret Huang
version: 1.0.0
description: 为 Vue 3 前端应用提供需求落点、页面实现、接口接入、路由权限、状态管理、公共组件复用与验证交付指导。适用于类似 `<vite-admin-web>`（Vite + Vue 3 + Pinia + `src/pages` + `src/api`）和 `<vue-cli-admin-web>`（Vue CLI + Vue 3 + Vuex + `src/views` + `src/apis`）的后台管理类项目；当需要新增或修改查询页、表格页、弹窗表单、路由菜单、权限控制、接口封装、公共组件、样式，或排查现有 Vue 项目问题时使用。
---

# Frontend Vue Dev

## Overview

先识别项目属于哪一类骨架，再沿用该项目现有的目录、请求封装、页面容器、路由权限和状态管理模式完成开发。默认优先复用项目里已经存在的查询表单、表格、弹窗、布局和工具函数，不额外引入一套新的后台页面范式。

## Read References

| File | 作用 | 何时读取 |
| --- | --- | --- |
| [references/common-playbook.md](references/common-playbook.md) | 通用识别流程、落点顺序、页面开发清单、验证方式 | 始终读取 |
| [references/<vite-admin-web>.md](references/<vite-admin-web>.md) | `<vite-admin-web>` 的 Vite + Pinia + `src/pages` 实战约定 | 目标项目使用 `vite`、`src/pages`、`src/api`、`Pinia` 时读取 |
| [references/api-integration-management-web.md](references/api-integration-management-web.md) | `<vue-cli-admin-web>` 的 Vue CLI + Vuex + `src/views` 实战约定 | 目标项目使用 `vue-cli-service`、`src/views`、`src/apis`、`Vuex`、`BaseQuery/BaseTable` 时读取 |

## Workflow

1. 识别项目骨架。
   - 先看 `package.json`、入口文件、路由目录、状态管理目录、请求封装文件。
   - 把项目归到以下两类之一：
     - `<vite-admin-web>` 型：`Vite + Vue 3 + Pinia + src/pages + src/api`
     - `<vue-cli-admin-web>` 型：`Vue CLI + Vue 3 + Vuex + src/views + src/apis`
2. 确认代码落点。
   - 页面文件放到当前业务域已有目录，不把 `views/pages`、`api/apis` 混写。
   - 先找同域已有页面、弹窗、常量、类型、API 文件，再决定新增或复用。
3. 编码前先做页面实施确认。
   - 对中大型需求，先列页面入口、路由与权限、查询条件、表格字段、弹窗/详情、依赖接口、预计改动文件。
   - 如果后端接口尚未稳定，先把前端依赖的接口 schema 和 mock 口径列清楚，再等待用户确认。
   - 在用户明确确认前，不直接进入代码落地。
4. 按项目现有范式实现功能。
   - 查询页、表格页、弹窗表单先复用项目已有页面容器或基础组件。
   - 接口统一走项目现有 `request` 封装，沿用返回结构、loading、鉴权和错误提示逻辑。
   - 仅在确实存在跨页面共享状态时才新增 store；局部页面状态优先放页面组件内部。
   - 只有新增菜单或独立页面入口时才改路由和权限元数据。
5. 做最小必要验证。
   - 至少检查编译、类型、受影响页面逻辑和导入路径。
   - 能跑项目已有 lint / unit test / build 时，优先跑与改动范围匹配的命令。

## Core Rules

- 优先照着同目录、同业务域、同交互形态的现有文件写，不凭空发明新结构。
- 保持技术栈原样：不要把 Vue CLI 项目改成 Vite，也不要把 Vuex 页面顺手改成 Pinia。
- 保持目录命名原样：`src/pages` 和 `src/views`、`src/api` 和 `src/apis` 不混用。
- 保持请求层原样：`<vite-admin-web>` 走 `@/utils/axios`，`<vue-cli-admin-web>` 走 `@/utils/request`。
- 保持权限模式原样：菜单展示和页面访问依赖路由 `meta.permission` 与现有用户权限过滤逻辑。
- 保持 UI 体系原样：继续使用 Element Plus、项目现有 Base 组件、已有样式目录和工具函数。
- 为简单列表页优先复用已有查询区 + 表格 + 分页套路，不为单个页面再造新基础组件。
- 仅在已有类型明显不足时补充 `types`；能复用现有接口类型时不要重复定义。
- 类注释、方法注释和关键逻辑注释尽量使用中文，至少说明用途和关键参数含义。
- mock 数据、演示配置或临时占位数据尽量集中管理，避免散落在多个页面组件中。
- 尽量避免魔法数和魔法字符串，优先提取为常量、枚举或集中配置。
- 对中大型需求，编码前先给“前端实施确认包”：页面入口、路由权限、查询区、表格列、交互动作、接口依赖、预计改动文件；等用户确认后再落代码。

## Output Expectations

- 简单改动：直接实现并说明改动落点与验证结果。
- 中等以上改动：先给出前端实施确认包，再实现页面、接口、路由、状态和验证。
- 设计说明默认用中文，重点写清楚页面入口、接口落点、权限处理、状态归属和验证方式。

## Do Not

- 不要跨项目复制一整套页面框架却不贴合当前仓库。
- 不要绕过统一请求封装直接在页面里裸写 `axios.create(...)`。
- 不要把局部弹窗开关、表格筛选条件之类的页面状态提升到全局 store。
- 不要新增与现有 Base 组件能力重复的查询表单或表格组件。
- 不要为了“顺手优化”去重构无关模块、切换 UI 库、改目录体系或批量改风格。
- 不要在后端接口 schema 和页面改动范围还没确认时，直接生成整页代码。
