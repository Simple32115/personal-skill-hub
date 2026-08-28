---
name: frontend-vue-init-dev
author: Garret Huang
version: 1.0.0
description: 为全新 Vue 前端项目提供初始化脚手架、基线选型与生成指引。用于从 0 到 1 创建基于 Vue 3 的新项目，尤其是使用 Vite / create-vue 搭建应用，补齐 TypeScript、Vue Router、Pinia、Element Plus 等基础能力，或在网络受限时离线生成一个可运行的 Vue 项目骨架。当用户提到初始化 Vue 项目、创建 Vue3 项目、搭建前端脚手架、create-vue、Vite、初始化 Router/Pinia、生成基础目录、从零开始建 Vue 应用时使用。
---

# Frontend Vue Init Dev

## Overview

先把“初始化 Vue 项目”拆成两件事：确认技术基线，再稳定生成一个可运行、可继续扩展的项目骨架。默认优先采用 Vue 官方当前推荐的 `create-vue` + Vite 方案；如果网络受限、需要离线可复用产物，优先运行本 skill 自带的 `scripts/render_vue_vite_scaffold.py`。

## Read References

始终先读：

| File | 作用 |
| --- | --- |
| [references/bootstrap-playbook.md](references/bootstrap-playbook.md) | 初始化流程、默认决策、create-vue 与本地脚手架的选择规则 |
| [references/scaffold-spec.md](references/scaffold-spec.md) | 本地脚手架支持的参数、生成文件、能力边界与验证重点 |

## Workflow

1. 先确认初始化输入。  
   至少确认目标目录、项目名、是“只出方案”还是“直接生成代码”、是否需要 TypeScript、Vue Router、Pinia、Element Plus。
2. 再判断走哪条初始化路径。  
   - 新项目且可联网时，默认优先走 Vue 官方 `create-vue`。  
   - 网络受限、需要在当前工作区内稳定复用、或用户明确要求直接落地文件时，优先运行 `scripts/render_vue_vite_scaffold.py`。  
   - 只有在用户明确要求 `Vue CLI` / `webpack` / 兼容旧项目体系时，才选择 Vue CLI 路径。
3. 生成后补最小基线。  
   至少补齐别名、入口文件、基础样式、页面骨架，以及用户明确要求的 Router / Pinia / UI 库。
4. 做最小验证。  
   检查目录结构、入口文件、脚本命令和导入路径是否自洽；如果当前环境可运行，再补一轮安装依赖与构建验证。

## Required Inputs

缺信息时优先补齐下面几项；如果用户没有全部提供，按保守默认值推进并在交付说明里写清假设：

- `output_dir`：输出目录
- `project_name`：项目目录名 / 包名
- 是否直接生成代码
- `typescript`：是否启用 TypeScript
- `with_router`：是否启用 Vue Router
- `with_pinia`：是否启用 Pinia
- `with_element_plus`：是否启用 Element Plus

可选输入：

- `package_manager`：`npm / pnpm / yarn / bun`
- 是否需要 ESLint / Prettier / Vitest
- 是否需要 API 请求层、环境变量模板、权限路由、后台管理基线

默认策略：

- 若用户只说“初始化一个 Vue 项目”，默认按 `Vue 3 + Vite`
- 若用户强调业务型后台或中后台项目，默认补 `TypeScript + Router + Pinia`
- 若用户只是做最小 Demo / 原型，默认不强加 UI 库
- 若当前仓库已存在包管理器锁文件，优先沿用；否则默认按 `npm` 给出命令

## Official Scaffold Path

当环境允许联网且用户希望使用官方脚手架时，优先使用 Vue 官方当前推荐命令：

```bash
npm create vue@latest
pnpm create vue@latest
yarn create vue@latest
bun create vue@latest
```

只在用户明确要求旧体系时才使用 Vue CLI。不要把 `vue create` 作为新项目默认路径。

## Run The Local Scaffold Script

需要离线、可重复、可直接写入代码时，运行：

```bash
py -3 scripts/render_vue_vite_scaffold.py ^
  --output-dir <target-dir> ^
  --project-name <project-name> ^
  [--package-manager npm] ^
  [--typescript] ^
  [--with-router] ^
  [--with-pinia] ^
  [--with-element-plus] ^
  [--force]
```

脚本会：

- 生成基于 Vue 3 + Vite 的最小项目骨架
- 按选项补齐 TypeScript / Router / Pinia / Element Plus
- 生成 `package.json`、入口文件、基础页面、样式与别名配置
- 输出下一步安装和启动命令

## Output Expectations

简单请求：

- 直接生成项目骨架
- 明确列出采用的默认值和可选能力

信息不完整但可以推进：

- 先给一个“Vue 初始化确认包”，至少写清项目名、目标目录、技术基线、是否启用 Router / Pinia / UI 库、采用官方脚手架还是本地脚本
- 再继续落地代码

复杂请求：

- 先初始化基础项目
- 再按目标业务类型继续补 API 封装、布局、权限、环境变量和测试基线

## After Generation

- 检查 `package.json` 的脚本命令与生成文件是否匹配
- 检查 `vite.config.*`、`tsconfig.json` / `jsconfig.json` 的别名与目录是否一致
- 若启用了 Router，确认存在 `router/index.*` 与 `views/`
- 若启用了 Pinia，确认 `stores/` 与入口 `app.use(createPinia())` 已接好
- 若启用了 Element Plus，确认主入口已注册并引入样式
- 若环境允许安装依赖，继续运行安装、开发启动和一次构建验证

## Do Not

- 不要把 Vue CLI 当成新项目默认方案
- 不要在初始化阶段一次性塞进业务无关的大量中后台代码
- 不要混写 Vite 和 webpack / Vue CLI 配置
- 不要在用户只要最小项目时强塞 Router、Pinia、Element Plus
- 不要在网络不可用时死等在线脚手架；直接切到本地脚手架方案
