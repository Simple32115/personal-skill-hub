# 本地 Vue 脚手架规格说明

## 脚本

`scripts/render_vue_vite_scaffold.py`

## 支持参数

- `--output-dir`：输出目录，脚本会在该目录下创建 `<project-name>`
- `--project-name`：项目目录名，同时用于 `package.json` 名称
- `--package-manager`：仅用于输出下一步命令，默认 `npm`
- `--typescript`：生成 TypeScript 版本
- `--with-router`：生成 Vue Router 基线
- `--with-pinia`：生成 Pinia 基线
- `--with-element-plus`：生成 Element Plus 基线
- `--force`：目标目录已存在时允许覆盖

## 生成文件

始终生成：

- `.gitignore`
- `index.html`
- `package.json`
- `vite.config.ts` 或 `vite.config.js`
- `src/main.ts` 或 `src/main.js`
- `src/App.vue`
- `src/style.css`

启用 TypeScript 时额外生成：

- `tsconfig.json`
- `env.d.ts`

未启用 TypeScript 时额外生成：

- `jsconfig.json`

启用 Router 时额外生成：

- `src/router/index.ts` 或 `src/router/index.js`
- `src/views/HomeView.vue`
- `src/views/AboutView.vue`

启用 Pinia 时额外生成：

- `src/stores/counter.ts` 或 `src/stores/counter.js`

## 依赖策略

基础依赖：

- `vue`
- `vite`
- `@vitejs/plugin-vue`

按选项补充：

- Router：`vue-router`
- Pinia：`pinia`
- Element Plus：`element-plus`
- TypeScript：`typescript`、`vue-tsc`

## 能力边界

本地脚手架只负责生成一个可运行、可继续扩展的最小骨架，不默认生成：

- ESLint / Prettier 配置
- Vitest / Cypress
- Axios 封装
- 环境变量分层
- 权限路由
- 后台布局系统
- 业务领域代码

这些内容应在项目初始化稳定后，再按真实需求继续补。

## 推荐使用场景

- 当前环境无法直接执行 `create-vue`
- 希望在工作区内快速批量初始化多个 Vue 项目
- 需要一个固定、可读、可被补丁修改的项目模板

## 不推荐使用场景

- 用户明确要求完整官方交互式脚手架体验
- 用户要求一并初始化 ESLint / Prettier / Vitest 等官方选项
- 目标项目必须跟随团队既有私有模板或 monorepo 规范
