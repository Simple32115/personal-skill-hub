# <版本号> 任务包目录

本目录用于存放当前版本的多任务开发包。每个 `task_xx` 是一个可独立运行 `$cross-app-fullstack-dev` 流程的小需求，但必须对齐版本级需求基线、契约、接口文档和测试矩阵。

## 任务清单

| 任务 | 说明 | 状态 | 负责人/会话 | 依赖 | 输出目录 |
| --- | --- | --- | --- | --- | --- |
| `task_00` |  | 未开始 / 进行中 / 已完成 / 阻塞 |  | 无 | `task_00/` |

## 全局对齐文档

| 文档 | 用途 |
| --- | --- |
| `../01-requirements-details.md` | 版本需求基线 |
| `../02-solution-design.md` | 版本总体架构和技术方案 |
| `../02-task-splitting.md` | 子任务边界和依赖拓扑 |
| `../03-contract-review.md` | 共享契约审查 |
| `../04-test-cases.md` | 版本级测试矩阵 |
| `../04-api-interface-docs.md` | 版本级接口索引 |

## 任务包建议结构

| 文件 | 说明 |
| --- | --- |
| `README.md` | 子任务概览和责任边界 |
| `task-brief.md` | 背景、范围、输入、输出、依赖 |
| `00-requirements-analysis.md` 到 `11-summary.md` | 子任务独立阶段产物 |
| `05-db-changes.sql` | 子任务 SQL，按应用/数据库分段 |

## 版本级合并要求

| 要求 | 说明 |
| --- | --- |
| 任务级测试 | 每个子任务必须先完成 `08-test-validation.md` |
| 任务级 E2E | 不涉及也要在 `09-e2e-validation.md` 说明原因 |
| MOCK_ALERT | 所有 mock/stub/临时替代必须汇总到版本收尾 |
| 版本级测试 | 全部子任务完成后，统一执行版本集成测试和 E2E |
