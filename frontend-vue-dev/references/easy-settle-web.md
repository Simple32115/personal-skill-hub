# <vite-admin-web> Reference

## Project Snapshot

- 技术栈：`Vite + Vue 3 + TypeScript + Pinia + Element Plus`
- 入口文件：`src/main.ts`
- 页面目录：`src/pages`
- API 目录：`src/api`
- 布局目录：`src/layout`
- 状态管理：`src/store`
- 请求封装：`src/utils/axios.ts`

## Key Structure

| 路径 | 用途 |
| --- | --- |
| `src/pages/<domain>/<feature>/index.vue` | 业务页面主文件 |
| `src/api/<domain>/<feature>.ts` | 同业务域接口封装 |
| `src/router/index.ts` | 静态路由 + 动态路由主入口 |
| `src/router/permission.*` | 登录态/权限相关路由处理 |
| `src/store/user.ts` | 用户、菜单、权限路由计算 |
| `src/layout/page/index.vue` | 常用查询 + 表格 + 分页页面容器 |
| `src/styles/*` | 全局样式和 Element Plus 样式覆写 |

## Implementation Pattern

### Standard page pattern

列表页优先沿用 `src/layout/page/index.vue`：

1. `query` 插槽放查询表单
2. `table` 插槽放 `el-table`
3. `v-model:pagination` 绑定分页对象
4. `@search` 回调统一触发查询

典型页面会包含：

- `queryData`
- `tableData`
- `pagination`
- `onSearch`
- `onReset`

### API pattern

- 统一从 `@/utils/axios` 发请求。
- 通用返回类型在 `src/api/base.ts`。
- 简单增删改查可复用 `useApi()` / `useApiData()` 的思路。
- 分页接口常见字段是 `pageIndex` / `pageSize`，但要以同域既有接口为准。

### Store pattern

- 全局能力主要在 Pinia store 中，如 `user`、`common`。
- 菜单和权限路由由 `user.ts` 内 getter 基于 `route.meta.permission` 过滤。
- 局部页面状态不要放进 Pinia。

## Routing and Permission

新增页面前先判断是否需要菜单入口：

- 需要入口：在 `src/router/index.ts` 的对应业务域 children 中新增路由。
- 不需要入口：优先作为已有页面的子弹窗、子组件或隐藏页。

新增路由时保持现有字段风格：

- `path`
- `meta.name`
- `meta.title`
- `meta.permission`
- `meta.icon`
- `meta.hidden`

## Coding Notes

- 当前项目用 `script setup lang="ts"` 很自然，优先延续。
- Vite 已配置自动导入 Vue、Vue Router、Pinia 与 Element Plus 能力，但本地组件和业务 API 仍显式导入。
- `vite.config.ts` 已配置 `@` 别名、Element Plus 自动引入、SCSS 全局注入，不要重复造一份。

## When Modifying a Page

1. 先找同业务域最近似页面，例如同一级 `src/pages/<domain>/...`
2. 复用现有查询项排列、分页对象字段、表格写法
3. 接口放回同域 `src/api/<domain>/...`
4. 若涉及权限入口，再补路由 `meta.permission`
5. 跑至少一次 `npm run build:dev`
