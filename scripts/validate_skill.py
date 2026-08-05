#!/usr/bin/env python3
"""Validate the qiaomu-wx-video package structure and pinned hashes."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


REQUIRED = [
    "SKILL.md", "README.md", "agents/interface.yaml", "agents/openai.yaml", "manifest.json",
    "release-lock.json", "references/workflow.md", "references/security.md",
    "evals/trigger_cases.json", "reports/output_quality_scorecard.md",
    "scripts/download_online.py",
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
    frontmatter_end = skill.find("\n---\n", 4)
    if frontmatter_end < 0:
        failures.append("unterminated SKILL.md frontmatter")
    else:
        frontmatter = skill[4:frontmatter_end]
        top_level_keys = [line.split(":", 1)[0] for line in frontmatter.splitlines() if line and not line[0].isspace() and ":" in line]
        if top_level_keys != ["name", "description"]:
            failures.append(f"SKILL.md frontmatter must contain only name and description, got: {top_level_keys}")
        description_line = next((line for line in frontmatter.splitlines() if line.startswith("description:")), "")
        if not description_line.removeprefix("description:").strip():
            failures.append("SKILL.md description must be populated on the description line")
    if "rollback boundary" not in skill.lower() or "trust" not in skill.lower():
        failures.append("governed boundaries missing from SKILL.md")
    worker_order = ["https://sph.litao.workers.dev/", "https://wx-dl.qiaomu.ai/"]
    for relative, content in (
        ("SKILL.md", skill),
        ("scripts/download_online.py", (root / "scripts/download_online.py").read_text(encoding="utf-8") if (root / "scripts/download_online.py").exists() else ""),
    ):
        positions = [content.find(worker) for worker in worker_order]
        if any(position < 0 for position in positions) or positions != sorted(positions):
            failures.append(f"online Worker order missing or incorrect in {relative}")
    openai_yaml = (root / "agents/openai.yaml").read_text(encoding="utf-8") if (root / "agents/openai.yaml").exists() else ""
    for required in ("allow_implicit_invocation: true", "$qiaomu-wx-video", "weixin.qq.com/sph"):
        if required not in openai_yaml:
            failures.append(f"agents/openai.yaml missing: {required}")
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
