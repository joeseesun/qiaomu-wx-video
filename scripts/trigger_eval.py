#!/usr/bin/env python3
"""Smoke-test the routing examples for qiaomu-wx-video."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


POSITIVE = ("视频号", "微信视频", "weixin.qq.com/sph", "wechat channels")
ACTION = ("下载", "保存", "解析", "提取", "download", "save", "extract")
NEGATIVE = ("不要下载", "只总结", "普通网页", "微信文章", "youtube", "bilibili", "抖音")
DESCRIPTION_REQUIRED_TERMS = ("weixin.qq.com/sph", "微信视频", "视频号", "下载", "保存", "解析", "提取")


def skill_description(root: Path) -> str:
    text = (root / "SKILL.md").read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return ""
    lines = text.splitlines()
    try:
        end = lines[1:].index("---") + 1
    except ValueError:
        return ""
    frontmatter = lines[1:end]
    description: list[str] = []
    collecting = False
    for line in frontmatter:
        if line.startswith("description:"):
            collecting = True
            value = line.split(":", 1)[1].strip().strip("|> ")
            if value:
                description.append(value)
            continue
        if collecting and line.startswith((" ", "\t")):
            description.append(line.strip())
            continue
        if collecting:
            break
    return " ".join(description).lower()


def predicts(text: str) -> bool:
    lowered = text.lower()
    return any(x in lowered for x in POSITIVE) and any(x in lowered for x in ACTION) and not any(x in lowered for x in NEGATIVE)


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate trigger fixtures.")
    parser.add_argument("skill_dir", nargs="?", default=".")
    parser.add_argument("--output")
    args = parser.parse_args()
    root = Path(args.skill_dir).resolve()
    cases = json.loads((root / "evals/trigger_cases.json").read_text(encoding="utf-8"))
    description = skill_description(root)
    missing_description_terms = [term for term in DESCRIPTION_REQUIRED_TERMS if term not in description]
    results = []
    for bucket, expected in (("should_trigger", True), ("should_not_trigger", False), ("near_neighbor", False)):
        for case in cases[bucket]:
            text = case["text"] if isinstance(case, dict) else case
            predicted = predicts(text)
            results.append({"bucket": bucket, "text": text, "expected": expected, "predicted": predicted, "passed": predicted == expected})
    payload = {
        "ok": all(x["passed"] for x in results) and not missing_description_terms,
        "total": len(results),
        "passed": sum(x["passed"] for x in results),
        "description_required_terms": list(DESCRIPTION_REQUIRED_TERMS),
        "missing_description_terms": missing_description_terms,
        "results": results,
    }
    rendered = json.dumps(payload, ensure_ascii=False, indent=2)
    print(rendered)
    if args.output:
        output = Path(args.output)
        if not output.is_absolute():
            output = root / output
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(rendered + "\n", encoding="utf-8")
    if not payload["ok"]:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
