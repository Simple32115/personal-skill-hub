# Common Playbook

## Stack Detection

先用下面这张表判断目标项目属于哪种公司内 Vue 骨架：

| 识别点 | `<vite-admin-web>` 型 | `<vue-cli-admin-web>` 型 |
| --- | --- | --- |
| 启动/构建 | `vite` / `vite build` | `vue-cli-service serve/build` |
| 页面目录 | `src/pages` | `src/views` |
| API 目录 | `src/api` | `src/apis` |
| 状态管理 | Pinia | Vuex |
| 典型页面容器 | `@/layout/page/index.vue` | `BaseQuery` + `BaseTable` |
| 路由组织 | `router/index.ts` 直接维护静态/动态路由 | `router/index.ts` + `router/module/*.ts` |
| 请求封装 | `@/utils/axios` | `@/utils/request` |

## Recommended Reading Order

1. 读 `package.json`
2. 读 `src/main.ts`
3. 读 `src/router/index.ts`
4. 读 `src/store/index.*`
5. 读请求封装文件
6. 读目标业务域的现有页面和 API 文件

## Change Workflow

### 1. Confirm the change shape

先判断本次需求属于哪一类：

- 新增列表查询页
- 既有页面加筛选项、列、按钮、弹窗
- 新增表单页或详情页
- 新增菜单入口/权限点
- 接口切换、参数调整、返回结构适配
- 公共组件/工具函数修复

### 2. Confirm the ownership boundary

按下面顺序落点：

1. 页面：`src/pages/...` 或 `src/views/...`
2. 弹窗/子组件：页面目录下的 `components/`
3. 常量：页面目录下的 `constant.ts` 或同域常量文件
4. 类型：复用业务域 `types`；没有再补
5. API：同业务域的 `src/api/...` 或 `src/apis/...`
6. 路由：仅新增页面入口时修改
7. Store：仅跨页面共享时修改

### 3. Implement with local patterns

- 列表查询页先找同业务域现成页面对照。
- 查询条件、分页、表格列、操作按钮优先保持现有命名。
- 弹窗打开方式、`v-model` 约定、`@ok` 回调优先沿用现有同类组件。
- 成功/失败消息优先复用请求层或项目已有交互，不重复弹提示。

## Feature Recipes

### Add a new list page

1. 复制同业务域最近似页面结构。
2. 接入同业务域 API 文件。
3. 沿用现有分页字段命名，例如 `pageIndex/pageSize` 或 `pageNum/pageSize`。
4. 只补本页必要的列、查询项和操作按钮。
5. 若页面需要新入口，再补路由和权限点。

### Add a dialog form

1. 优先放在页面目录下 `components/`。
2. 对外暴露最小必要 props，例如 `visible`、`row`、`id`。
3. 保存成功后由父页面统一刷新列表，避免子组件直接改父列表数据。
4. 对复杂表单先找同类型弹窗或 BaseForm 用法再写。

### Add or change an API

1. 把接口写在对应业务域 API 文件。
2. 复用统一请求实例和通用响应类型。
3. 参数命名、分页参数位置、文件下载方式沿用当前项目既有封装。
4. 页面层只关心调用与数据绑定，不重复写鉴权和错误兜底。

### Add a route

1. 先确认是否真的是新菜单或独立入口。
2. 维持当前项目的路由组织方式。
3. 补齐 `meta.title`、`meta.icon`、`meta.permission`、`hidden` 等既有字段。
4. 检查权限过滤逻辑是否会自动纳入新路由。

## Validation

按改动范围从轻到重选择：

| 类型 | 优先验证 |
| --- | --- |
| 页面/样式微调 | 编译通过，页面导入路径正确，关键交互可执行 |
| 查询表格/弹窗 | 编译通过，查询、翻页、弹窗开关、保存回刷正常 |
| 路由/权限 | 编译通过，菜单可见性、跳转、无权限场景正常 |
| 请求层/API 调整 | 编译通过，参数格式和返回解析符合原有封装 |

常用命令：

- `<vite-admin-web>`: `npm run build:dev`
- `<vue-cli-admin-web>`: `npm run build:dev`, `npm run lint`, `npm run test:unit`

## Red Flags

- 把局部页面逻辑硬塞进全局 store
- 为一个页面新造通用组件
- 混用两套分页字段命名
- 改了路由但没补权限元数据
- 绕开统一请求封装导致 token / loading / 错误提示失效
- 引入和当前仓库无关的新依赖解决一个局部问题
