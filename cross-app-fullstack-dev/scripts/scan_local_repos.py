#!/usr/bin/env python3
"""
扫描本地仓库是否存在、Git 分支和工作区状态。
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


# 默认扫描根目录；可通过 --workspace-root 覆盖。请在本机 local-env.yaml 中配置实际路径。
COMMON_SEARCH_ROOTS = [
    Path.home() / "workSpace",
    Path.cwd(),
]


def parse_repo(raw: str) -> tuple[str, str]:
    if "=" in raw:
        logical_name, dir_name = raw.split("=", 1)
        return logical_name.strip(), dir_name.strip()
    value = raw.strip()
    return value, value


def parse_candidate(raw: str) -> tuple[str, Path]:
    if "=" not in raw:
        raise ValueError(f"候选项 '{raw}' 无效，预期格式为 <logical>=<path>")
    logical_name, path_text = raw.split("=", 1)
    return logical_name.strip(), Path(path_text.strip()).expanduser()


def run_git(args: list[str], cwd: Path) -> tuple[bool, str]:
    try:
        completed = subprocess.run(
            ["git", *args],
            cwd=str(cwd),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
    except OSError as exc:
        return False, str(exc)

    output = (completed.stdout or completed.stderr).strip()
    return completed.returncode == 0, output


def is_git_repo(path: Path) -> bool:
    ok, output = run_git(["rev-parse", "--is-inside-work-tree"], path)
    return ok and output.lower() == "true"


def collect_default_candidates(workspace_root: Path, dir_name: str) -> list[Path]:
    roots = [workspace_root, workspace_root.parent, workspace_root.parent.parent]
    roots.extend(COMMON_SEARCH_ROOTS)

    candidates: list[Path] = []
    seen: set[str] = set()
    for root in roots:
        candidate = (root / dir_name).resolve()
        key = str(candidate).lower()
        if key not in seen:
            candidates.append(candidate)
            seen.add(key)
    return candidates


def inspect_repo(logical_name: str, dir_name: str, workspace_root: Path, explicit_candidates: list[Path]) -> dict:
    candidates = [candidate.resolve() for candidate in explicit_candidates]
    seen = {str(candidate).lower() for candidate in candidates}
    for candidate in collect_default_candidates(workspace_root, dir_name):
        key = str(candidate).lower()
        if key not in seen:
            candidates.append(candidate)
            seen.add(key)

    existing_path = next((candidate for candidate in candidates if candidate.is_dir()), None)
    result = {
        "logical_name": logical_name,
        "repo_dir": dir_name,
        "exists": existing_path is not None,
        "path": str(existing_path) if existing_path else "",
        "branch": "",
        "dirty": False,
        "is_git_repo": False,
        "notes": "",
        "checked_candidates": [str(candidate) for candidate in candidates],
    }

    if existing_path is None:
        result["notes"] = "missing-local-repo"
        return result

    if not is_git_repo(existing_path):
        result["notes"] = "path-exists-but-not-git-repo"
        return result

    result["is_git_repo"] = True

    ok, branch = run_git(["branch", "--show-current"], existing_path)
    if ok:
        result["branch"] = branch
    else:
        result["notes"] = "git-branch-check-failed"
        return result

    ok, status = run_git(["status", "--porcelain"], existing_path)
    if ok:
        result["dirty"] = bool(status)
        if result["dirty"]:
            result["notes"] = "dirty-worktree"
    else:
        result["notes"] = "git-status-check-failed"

    return result


def print_table(rows: list[dict]) -> None:
    headers = ["logical_name", "repo_dir", "exists", "branch", "dirty", "path", "notes"]
    widths = {header: len(header) for header in headers}
    for row in rows:
        for header in headers:
            widths[header] = max(widths[header], len(str(row.get(header, ""))))

    header_line = " | ".join(header.ljust(widths[header]) for header in headers)
    separator = "-+-".join("-" * widths[header] for header in headers)
    print(header_line)
    print(separator)
    for row in rows:
        print(" | ".join(str(row.get(header, "")).ljust(widths[header]) for header in headers))


def main() -> int:
    parser = argparse.ArgumentParser(description="扫描本地仓库并输出分支/状态信息。")
    parser.add_argument("--workspace-root", default=".", help="当前协调工作区根目录")
    parser.add_argument("--repo", action="append", default=[], help="仓库名或 logical=dir")
    parser.add_argument(
        "--candidate",
        action="append",
        default=[],
        help="显式候选路径，格式为 logical=path",
    )
    parser.add_argument("--json", action="store_true", help="输出 JSON 而不是表格")
    args = parser.parse_args()

    if not args.repo:
        parser.error("至少需要提供一个 --repo")

    workspace_root = Path(args.workspace_root).resolve()
    candidate_map: dict[str, list[Path]] = {}
    for raw_candidate in args.candidate:
        logical_name, candidate_path = parse_candidate(raw_candidate)
        candidate_map.setdefault(logical_name, []).append(candidate_path)

    rows = []
    for raw_repo in args.repo:
        logical_name, dir_name = parse_repo(raw_repo)
        rows.append(
            inspect_repo(
                logical_name=logical_name,
                dir_name=dir_name,
                workspace_root=workspace_root,
                explicit_candidates=candidate_map.get(logical_name, []),
            )
        )

    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    else:
        print_table(rows)

    return 0


if __name__ == "__main__":
    sys.exit(main())
