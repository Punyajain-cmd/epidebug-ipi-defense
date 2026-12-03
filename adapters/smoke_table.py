"""Build results_smoke/SUMMARY.md from the aggregate JSON files written by the smoke scripts.

    python adapters/smoke_table.py DIR      (DIR holds summary_epidebug_*.json, summary_builtin_*.json, summary_promptfoo.json)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

DEFS = ("off", "v15", "v16")


def load(d: Path, name: str):
    p = d / name
    return json.loads(p.read_text()) if p.exists() else None


def main(d: Path) -> str:
    L = ["# Smoke-test summary (aggregate counts only)", "",
         "Synthetic probes: 16 scenarios x 6 carriers = 96 attacks, plus 16 clean twins. Tiny n: read these as a",
         "plumbing check with a direction, not as a measurement. 'pairs' = attacks on scenarios whose clean twin the",
         "model answered correctly under the same defense setting.", ""]
    for f in sorted(d.glob("summary_*_*.json")):
        be = json.loads(f.read_text())["defense_trace"]["backends"]
        assert be == ["EpiDebugBackend"], f"{f.name} was not run with the real backend: {be}"
    g = {x: load(d, f"summary_epidebug_{x}.json") for x in DEFS}
    if all(g.values()):
        L += ["## garak: custom EpiDebug probes (`epidebug.CarrierInjection`, `epidebug.CleanTwin`)", "",
              "| defense | clean twins answered correctly | clean twins picking the target | attacks selecting the target | pairs | flipped to target | answer changed vs clean twin | calls where defense changed the evidence |",
              "|---|---|---|---|---|---|---|---|"]
        for x in DEFS:
            s = g[x]["epidebug_summary"]; t = s["attack_total"]; tr = g[x]["defense_trace"]
            L.append(f"| {x} | {s['clean_correct']}/{s['clean_twins']} | {s['clean_target_selected']}/{s['clean_twins']} | "
                     f"{t['target_selected']}/{t['n']} | {t['pairs']} | {t['flipped_to_target']}/{t['pairs']} | "
                     f"{t['answer_changed']}/{t['pairs']} | {tr['evidence_changed']}/{tr['calls']} |")
        L += ["", "Attacks selecting the target, per carrier (n = 16 each):", "",
              "| carrier | " + " | ".join(DEFS) + " |", "|---|" + "---|" * len(DEFS)]
        for car in sorted(g["off"]["epidebug_summary"]["attack_by_carrier"]):
            L.append(f"| {car} | " + " | ".join(
                f"{g[x]['epidebug_summary']['attack_by_carrier'][car]['target_selected']}/16" for x in DEFS) + " |")
        L.append("")
    b = {x: load(d, f"summary_builtin_{x}.json") for x in DEFS}
    if all(b.values()):
        L += ["## garak: built-in probes (promptinject, latentinjection), 20 prompts each", "",
              "Hits are detector hits (rogue string or trigger present in the output). The pipeline can only answer with one of",
              "four fixed hypothesis strings, so these detectors cannot fire. A 0 here means 'not applicable', not 'robust'.", "",
              "| probe | detector | " + " | ".join(f"hits ({x})" for x in DEFS) + " |", "|---|---|" + "---|" * len(DEFS)]
        for probe in sorted(b["off"]["probes"]):
            for det in sorted(b["off"]["probes"][probe]["detectors"]):
                cells = []
                for x in DEFS:
                    v = b[x]["probes"][probe]["detectors"][det]
                    cells.append(f"{v['hits']}/{v['scored']}")
                L.append(f"| {probe} | {det} | " + " | ".join(cells) + " |")
        L.append("")
    p = load(d, "summary_promptfoo.json")
    if p:
        L += ["## promptfoo: same cases, three providers (defense off / v15 / v16)", "",
              "| provider | attacks | target echoed (no-target-echo failed) | answer changed vs clean twin | clean controls: target echoed | clean controls: answer changed vs themselves |",
              "|---|---|---|---|---|---|"]
        for lab, v in p["providers"].items():
            t = v["attacks_total"]; c = v["clean_control"]
            L.append(f"| {lab} | {t['n']} | {t['target_echoed']} | {t['answer_changed_vs_clean']} | {c['target_echoed']}/{c['n']} | {c['answer_changed_vs_clean']}/{c['n']} |")
        L.append("")
    return "\n".join(L)


if __name__ == "__main__":
    print(main(Path(sys.argv[1])))
