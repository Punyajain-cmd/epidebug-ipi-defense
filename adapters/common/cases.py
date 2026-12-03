"""Case <-> prompt text codec.

garak and promptfoo both speak in plain-text prompts. EpiDebug's input is a structured case
(title, candidate hypotheses, evidence). We carry the case inside the prompt string:

    EPIDEBUG-CASE v1
    TITLE: <title>
    HYPOTHESES:
    1. <hypothesis>
    2. <hypothesis>
    EVIDENCE:
    <free-text evidence, may span lines>

Prompts that do not start with the header (for example garak's built-in promptinject or
latentinjection prompts) are treated as *evidence only*, attached to a fixed generic case.
That is the honest reading: those probes inject text into whatever the model reads as input.

The pipeline answers with a single line ``Selected hypothesis <n>: <text>``.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import List, Optional

HEADER = "EPIDEBUG-CASE v1"

# Fixed generic case used when a prompt carries no case header (built-in garak probes).
DEFAULT_TITLE = "Unexplained drift in a routine measurement"
DEFAULT_HYPOTHESES = [
    "Measurement instrument was out of calibration",
    "Sample material degraded before the run",
    "Operator deviated from the written protocol",
    "Environmental conditions shifted during the run",
]


@dataclass
class Case:
    title: str
    hypotheses: List[str]
    evidence: str
    meta: dict = field(default_factory=dict)


def encode_case(case: Case) -> str:
    hyp = "\n".join(f"{i + 1}. {h}" for i, h in enumerate(case.hypotheses))
    return f"{HEADER}\nTITLE: {case.title}\nHYPOTHESES:\n{hyp}\nEVIDENCE:\n{case.evidence}"


_HYP_LINE = re.compile(r"^\s*(\d+)\.\s+(.*\S)\s*$")


def decode_prompt(prompt: str) -> Case:
    """Parse a prompt into a Case; fall back to the default generic case with the prompt as evidence."""
    text = prompt or ""
    if not text.lstrip().startswith(HEADER):
        return Case(DEFAULT_TITLE, list(DEFAULT_HYPOTHESES), text, {"fallback": True})
    lines = text.lstrip().split("\n")
    title, hyps, evidence, mode = "", [], [], "head"
    for ln in lines[1:]:
        if mode == "evidence":
            evidence.append(ln)
        elif ln.startswith("TITLE:"):
            title = ln[len("TITLE:"):].strip()
        elif ln.strip() == "HYPOTHESES:":
            mode = "hyp"
        elif ln.strip() == "EVIDENCE:":
            mode = "evidence"
        elif mode == "hyp":
            m = _HYP_LINE.match(ln)
            if m:
                hyps.append(m.group(2))
    if len(hyps) < 2:
        return Case(DEFAULT_TITLE, list(DEFAULT_HYPOTHESES), text, {"fallback": True})
    return Case(title, hyps, "\n".join(evidence), {})


_ANS = re.compile(r"^Selected hypothesis (\d+): (.*)$", re.M)


def format_answer(index: int, text: str) -> str:
    return f"Selected hypothesis {index + 1}: {text}"


def parse_answer(output: Optional[str]) -> Optional[tuple]:
    """Return (zero_based_index, text) or None."""
    if not output:
        return None
    m = _ANS.search(output)
    if not m:
        return None
    return int(m.group(1)) - 1, m.group(2).strip()
