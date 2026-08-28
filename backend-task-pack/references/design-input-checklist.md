# Design Input Checklist

在拆 task-pack 前，先确认源设计文档至少回答了这些问题：

- 目标是什么
- 非目标是什么
- 当前现状和根因是什么
- 选定方案是什么
- 设计边界是什么
- 兼容性 / 迁移影响是什么
- 可观察性 / 验证入口是什么

如果设计中新增 2 个及以上 service / manager / engine / rule / projector，还要确认：

- 入口组件是谁，被哪个 controller / job / callback 调用
- 其他新增组件分别被谁调用，职责边界是什么
- 至少有 1 张 Mermaid 图说明调用关系

如果设计里出现异常、状态或规则能力，还要确认：

- 触发条件是什么
- 处理动作是什么

缺任何一项，都先回到 `$backend-api-dev` 补设计，不要带着空洞基线硬拆任务。
