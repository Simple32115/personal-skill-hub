# Vue 新项目初始化流程

## 1. 先确认关键输入

至少确认：

- 输出目录 `output_dir`
- 项目名 `project_name`
- 是“只出初始化方案”还是“直接生成代码”
- 是否启用 TypeScript
- 是否启用 Vue Router
- 是否启用 Pinia
- 是否启用 Element Plus

可选再问：

- 包管理器 `npm / pnpm / yarn / bun`
- 是否需要 ESLint / Prettier / Vitest
- 是否面向中后台场景

## 2. 默认决策

截至 2026-04-23，Vue 官方文档仍推荐新项目使用 `create-vue` 来生成 Vite 项目；Vue CLI 处于 maintenance mode。默认决策如下：

- 新项目默认：`Vue 3 + Vite`
- 业务型后台项目默认：`TypeScript + Vue Router + Pinia`
- 最小 Demo 默认：不强加 UI 库
- 只有用户明确要求旧体系时才走 `Vue CLI`

## 3. 选择初始化路径

### 路径 A：官方脚手架

适用：

- 可以联网安装依赖
- 用户明确希望使用官方 `create-vue`
- 需要 ESLint / Prettier / Vitest 等由官方交互式流程一起补齐

优先命令：

```bash
npm create vue@latest
pnpm create vue@latest
yarn create vue@latest
bun create vue@latest
```

### 路径 B：本地离线脚手架

适用：

- 网络受限
- 需要在当前仓库内可重复生成
- 用户明确要求直接把文件写出来
- 希望避免交互式命令，直接拿到稳定骨架

执行：

```bash
py -3 scripts/render_vue_vite_scaffold.py ^
  --output-dir <target-dir> ^
  --project-name <project-name> ^
  [--typescript] ^
  [--with-router] ^
  [--with-pinia] ^
  [--with-element-plus]
```

## 4. 初始化确认包模板

在真正生成代码前，建议先收口成下面这类确认信息：

- 目标目录：`<output_dir>/<project_name>`
- 技术基线：`Vue 3 + Vite`
- 语言：`TypeScript` 或 `JavaScript`
- 路由：开 / 关
- 状态管理：开 / 关
- UI 库：`Element Plus` 或无
- 生成方式：`create-vue` 或本地脚手架
- 下一步是否继续安装依赖与验证

## 5. 生成后的最小验证

- `package.json` 是否存在且脚本命令合理
- 主入口是否能挂载 `App.vue`
- `vite.config.*` 与路径别名是否匹配
- 启用 Router 时是否有 `router/index.*`
- 启用 Pinia 时是否在主入口完成注册
- 启用 Element Plus 时是否已引入样式并 `app.use(ElementPlus)`

## 6. 常见风险

- 用户只说“建个 Vue 项目”，却默认加了过重的业务模板
- 把 `vue create` 当成新项目标准方案
- 写了 `RouterView` 却没真正生成路由文件
- `@` 别名只配了构建，没配 `tsconfig` / `jsconfig`
- 生成了 TypeScript 文件，却遗漏 `env.d.ts` 或 `vue-tsc`
- 在无网环境中仍坚持在线拉脚手架，导致初始化停滞
