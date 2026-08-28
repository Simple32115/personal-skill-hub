# <vue-cli-admin-web> Reference

## Project Snapshot

- 技术栈：`Vue CLI + Vue 3 + TypeScript + Vuex + Element Plus`
- 入口文件：`src/main.ts`
- 页面目录：`src/views`
- API 目录：`src/apis`
- 路由目录：`src/router` 与 `src/router/module`
- 状态管理：`src/store/modules`
- 请求封装：`src/utils/request.ts`

## Key Structure

| 路径 | 用途 |
| --- | --- |
| `src/views/<domain>/<feature>/index.vue` | 业务页面主文件 |
| `src/views/<domain>/<feature>/components/*` | 页面级弹窗、子组件 |
| `src/views/<domain>/<feature>/constant.ts` | 查询项、表格列等页面配置 |
| `src/apis/<domain>/<feature>.ts` | 同业务域接口封装 |
| `src/router/module/*.ts` | 各业务域子路由 |
| `src/store/modules/*.ts` | Vuex 模块 |
| `src/components/BaseQuery` | 查询区基础组件 |
| `src/components/BaseTable` | 表格 + 操作列 + 分页基础组件 |

## Implementation Pattern

### Standard list page pattern

后台列表页优先沿用 `BaseQuery + BaseTable` 套路：

1. 查询区表单数据放在 `queryData.form`
2. 查询布局配置放在 `queryData.layouts`
3. 表格数据、列、操作按钮、分页统一放 `tableData`
4. 弹窗状态用 `reactive` 局部对象维护

常见页面拆分：

- `index.vue`: 页面编排
- `constant.ts`: 查询项与列配置
- `components/*.vue`: 编辑弹窗、选择器、映射对话框

### API pattern

- 统一从 `@/utils/request` 发请求。
- 返回结构通常使用 `IResponse` / `IPaginationResponse`。
- 分页接口常见为请求体 + `params` 同时传 `pageNum/pageSize`，优先照着同域既有接口写。
- `request.ts` 已统一处理 token、loading、错误提示、灰度头和批量请求，不要在页面里重复实现。

### Store and permission pattern

- 权限路由来自 `src/router/index.ts` 的 `asyncRoutesMap`。
- `src/store/modules/permission.ts` 会根据接口返回的菜单权限过滤路由。
- 新菜单入口通常需要同时补：
  - 对应 `router/module/*.ts`
  - `meta.title`
  - `meta.icon`
  - `meta.permission`

## Routing Notes

新增 settle 等业务域页面时，优先改该域对应的 `router/module/*.ts`，不要把子路由直接散落回根路由文件。

路由文件中的组件引入惯例：

- `const Customer = () => import('@/views/settle/customer/index.vue')`
- 再把组件挂到默认导出的 route 数组中

## When Modifying a Page

1. 先找同业务域同交互形态页面，例如 `src/views/settle/*`
2. 复用 `BaseQuery` 和 `BaseTable`
3. 复用页面目录下 `components/` 和 `constant.ts` 的拆分方式
4. 接口写进 `src/apis/<domain>/...`
5. 只有跨页面共享或权限数据才碰 Vuex

## Validation

优先执行：

1. `npm run build:dev`
2. `npm run lint`
3. 若改动触及已有单测覆盖区域，再执行 `npm run test:unit`
