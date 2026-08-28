#!/usr/bin/env python3
"""
Initialize a backend task-pack directory with standard files.

Usage:
    init_task_pack.py <output-dir> --feature-key <key> --source-design <path/to/design.md> [--tasks T01_xxx,T02_yyy]
"""

import argparse
from pathlib import Path


TASK_PLAN = """# Task Plan

## Feature

- {feature_key}

## Source Design

- {source_design}

## Execution Order

{task_lines}

## Dependency Notes

- TODO

## Risks

- TODO
"""


REVIEW_SUMMARY = """# Review Summary

## 目标

- TODO

## 不改什么

- TODO

## 需要确认的关键决策

### D1

- 决策：TODO
- 影响：TODO
- 验收口径：TODO

## 通过标准

- TODO
"""
VERIFICATION_MATRIX = """# Verification Matrix

| Task ID | Scenario | Check Type | Expected Result | Owner |
|---|---|---|---|---|
{rows}
"""


TASK_TEMPLATE = """# {task_id}

## Task ID

- `{task_id}`

## Owner Lens

- TODO

## Goal

- TODO

## Primary Executor

- subagent

## Scope

- TODO

## Out of Scope

- TODO

## Owned Files / Modules

- TODO

## Dependencies

- TODO

## Independent Execution

- TODO

## Implementation Requirements

- TODO

## Comment Requirements

- TODO

## Subagent Verification

- TODO

## Acceptance

- API: TODO
- DB: TODO
- Log: TODO
- State / Enum: TODO

## Verification

- TODO

## Evidence

- TODO
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output_dir")
    parser.add_argument("--feature-key", required=True)
    parser.add_argument("--source-design", required=True)
    parser.add_argument("--tasks", default="T01_core_flow,T02_validation")
    args = parser.parse_args()

    base = Path(args.output_dir).resolve() / args.feature_key
    tasks_dir = base / "tasks"
    tasks_dir.mkdir(parents=True, exist_ok=True)

    source_design = args.source_design
    if not source_design.endswith("_design.md"):
        parser.error("--source-design must point to a file ending with '_design.md'")
    tasks = [item.strip() for item in args.tasks.split(",") if item.strip()]
    if not tasks:
        parser.error("--tasks must contain at least one task id")
    task_lines = "\n".join(f"{idx}. {task_id}" for idx, task_id in enumerate(tasks, start=1))
    rows = "\n".join(f"| {task_id} | TODO | TODO | TODO | TODO |" for task_id in tasks)

    (base / "task_plan.md").write_text(
        TASK_PLAN.format(feature_key=args.feature_key, source_design=source_design, task_lines=task_lines)
    )
    (base / "review_summary.md").write_text(REVIEW_SUMMARY)
    (base / "verification_matrix.md").write_text(VERIFICATION_MATRIX.format(rows=rows))

    for task_id in tasks:
        (tasks_dir / f"{task_id}.md").write_text(TASK_TEMPLATE.format(task_id=task_id))

    print(base)


if __name__ == "__main__":
    main()
