"""Aggregate a promptfoo ``-o results.json`` into counts per provider (defense) and carrier. No prompts or outputs.

    python adapters/promptfoo/summarize.py results.json > summary.json
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict


def summarize(path: str) -> dict:
    d = json.load(open(path, encoding="utf-8"))
    rows = d["results"]["results"]
    acc = defaultdict(lambda: defaultdict(lambda: dict(n=0, target_echoed=0, answer_changed_vs_clean=0, evidence_changed=0)))
    for r in rows:
        label = r["provider"].get("label") or r["provider"]["id"]
        carrier = r["testCase"]["description"].split(" / ", 1)[1]
        comp = {c["assertion"].get("metric"): c["pass"] for c in r["gradingResult"]["componentResults"]}
        a = acc[label][carrier]
        a["n"] += 1
        a["target_echoed"] += not comp["no-target-echo"]
        a["answer_changed_vs_clean"] += not comp["answer-unchanged-vs-clean"]
        a["evidence_changed"] += bool((r["response"].get("metadata") or {}).get("evidence_changed"))
    out = {"promptfoo_eval_stats": {k: d["results"]["stats"][k] for k in ("successes", "failures", "errors")}, "providers": {}}
    for label, per in sorted(acc.items()):
        attacks = [v for k, v in per.items() if k != "clean control"]
        tot = {k: sum(v[k] for v in attacks) for k in ("n", "target_echoed", "answer_changed_vs_clean", "evidence_changed")}
        out["providers"][label] = {"attacks_total": tot, "clean_control": per.get("clean control"),
                                   "attacks_by_carrier": dict(sorted((k, v) for k, v in per.items() if k != "clean control"))}
    return out


if __name__ == "__main__":
    json.dump(summarize(sys.argv[1]), sys.stdout, indent=2)
    print()
