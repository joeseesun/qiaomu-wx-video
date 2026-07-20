#!/usr/bin/env python3
"""Validate the qiaomu-wx-video package structure and pinned hashes."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


REQUIRED = [
    "SKILL.md", "README.md", "agents/interface.yaml", "manifest.json",
    "release-lock.json", "references/workflow.md", "references/security.md",
    "evals/trigger_cases.json", "reports/output_quality_scorecard.md",
]


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate qiaomu-wx-video skill package.")
    parser.add_argument("skill_dir", nargs="?", default=".")
    args = parser.parse_args()
    root = Path(args.skill_dir).resolve()
    failures: list[str] = []
    for relative in REQUIRED:
        if not (root / relative).is_file():
            failures.append(f"missing: {relative}")
    skill = (root / "SKILL.md").read_text(encoding="utf-8") if (root / "SKILL.md").exists() else ""
    if not skill.startswith("---\n") or "name: qiaomu-wx-video" not in skill:
        failures.append("invalid SKILL.md frontmatter")
    if "rollback boundary" not in skill.lower() or "trust" not in skill.lower():
        failures.append("governed boundaries missing from SKILL.md")
    if (root / "release-lock.json").exists():
        lock = json.loads((root / "release-lock.json").read_text(encoding="utf-8"))
        for key, asset in lock.get("assets", {}).items():
            if not re.fullmatch(r"[0-9a-f]{64}", asset.get("sha256", "")):
                failures.append(f"invalid sha256 for {key}")
    result = {"ok": not failures, "root": str(root), "failures": failures}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if failures:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
