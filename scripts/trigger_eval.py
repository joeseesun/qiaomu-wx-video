#!/usr/bin/env python3
"""Smoke-test the routing examples for qiaomu-wx-video."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


POSITIVE = ("视频号", "weixin.qq.com/sph", "wechat channels")
ACTION = ("下载", "保存", "解析", "download", "save")
NEGATIVE = ("不要下载", "只总结", "普通网页", "youtube", "bilibili", "抖音")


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
    results = []
    for bucket, expected in (("should_trigger", True), ("should_not_trigger", False), ("near_neighbor", False)):
        for case in cases[bucket]:
            text = case["text"] if isinstance(case, dict) else case
            predicted = predicts(text)
            results.append({"bucket": bucket, "text": text, "expected": expected, "predicted": predicted, "passed": predicted == expected})
    payload = {"ok": all(x["passed"] for x in results), "total": len(results), "passed": sum(x["passed"] for x in results), "results": results}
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
