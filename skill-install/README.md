# Skill Install

本目录是协调仓级 skill 安装辅助入口。

当前仓已经安装默认跨应用协同 skill：

- `.codex/skills/cross-app-fullstack-dev`

安装具体应用 skill 前必须先做两件事：

1. 基于 `local-env.yaml` 或 `local-env.example.yaml` 输出安装计划。
2. 获得用户明确确认目标应用和 AI 客户端。

当前 `install-skills.py` 是安全占位脚本，不会直接安装或覆盖任何 skill。需要真实安装时，先补齐安装计划和来源路径，再按确认结果执行。
