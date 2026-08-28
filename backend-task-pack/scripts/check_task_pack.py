#!/usr/bin/env python3
"""
Validate backend task-pack structure and required sections.

Usage:
    check_task_pack.py <task-pack-dir> [--strict-order] [--allow-single-task]
"""

import argparse
import re
import sys
from pathlib import Path


ROOT_FILES = ("review_summary.md", "task_plan.md", "verification_matrix.md")
TASK_SECTIONS = (
    "## Task ID",
    "## Owner Lens",
    "## Primary Executor",
    "## Goal",
    "## Scope",
    "## Out of Scope",
    "## Owned Files / Modules",
    "## Dependencies",
    "## Independent Execution",
    "## Implementation Requirements",
    "## Comment Requirements",
    "## Subagent Verification",
    "## Acceptance",
    "## Verification",
    "## Evidence",
)


def fail(message):
    print(f"[ERROR] {message}")
    sys.exit(1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("task_pack_dir")
    parser.add_argument("--strict-order", action="store_true")
    parser.add_argument("--allow-single-task", action="store_true")
    args = parser.parse_args()

    base = Path(args.task_pack_dir).resolve()
    if not base.exists() or not base.is_dir():
        fail(f"task-pack directory not found: {base}")

    for file_name in ROOT_FILES:
        if not (base / file_name).exists():
            fail(f"missing root file: {file_name}")

    task_plan = (base / "task_plan.md").read_text()
    if "## Source Design" not in task_plan:
        fail("task_plan.md missing section: ## Source Design")

    tasks_dir = base / "tasks"
    if not tasks_dir.exists() or not tasks_dir.is_dir():
        fail("missing tasks directory")

    task_files = sorted(tasks_dir.glob("T*.md"))
    if not task_files:
        fail("no task cards found under tasks/")
    if len(task_files) < 2 and not args.allow_single_task:
        fail("task-pack must contain at least two task cards unless --allow-single-task is used")

    if args.strict_order:
        ids = [task_file.stem for task_file in task_files]
        expected = sorted(ids, key=lambda x: [int(n) if n.isdigit() else n for n in re.split(r"(\d+)", x)])
        if ids != expected:
            fail("task card filenames are not in stable order")

    for task_file in task_files:
        content = task_file.read_text()
        if not content.startswith("# "):
            fail(f"{task_file.name} must start with a title")
        for section in TASK_SECTIONS:
            if section not in content:
                fail(f"{task_file.name} missing section: {section}")

    print("[OK] task pack is valid")


if __name__ == "__main__":
    main()
