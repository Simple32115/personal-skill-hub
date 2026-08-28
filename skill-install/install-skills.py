#!/usr/bin/env python3
"""Safe placeholder for future project skill installation.

This repository keeps skill installation behind an explicit planning and
confirmation step. The real installer should be wired only after the target
apps, client directories, and source skill paths are confirmed.
"""

from __future__ import annotations


def main() -> int:
    print(
        "skill-install is not wired yet. "
        "Generate an install plan and get user confirmation before applying skills."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
