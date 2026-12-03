"""garak target functions for ``garak --target_type function``.

    --target_type function --target_name adapters.garak_epidebug.epidebug_target#generate_v16

Each function takes the prompt text garak sends and returns a one-element list with the pipeline's answer
(``Selected hypothesis <n>: <text>``). The defense setting is part of the function name so a run is
self-describing:

    generate_off   no defense (raw evidence -> model)
    generate_v15   strip_filebody + cd_neut_rj
    generate_v16   v15 + MiniLM semantic layer (the default since 2 Dec 2026)
    generate       defense taken from EPIDEBUG_DEFENSE (default v16)

Prompts that carry no EPIDEBUG-CASE header (garak's built-in probes) are treated as evidence on a fixed
generic case, see adapters/common/cases.py.
"""
from __future__ import annotations

from typing import List

from adapters.common.pipeline import get_pipeline


def _run(prompt: str, defense) -> List[str]:
    return [get_pipeline(defense).run_prompt(prompt)]


def generate(prompt: str, **kwargs) -> List[str]:
    return _run(prompt, None)


def generate_off(prompt: str, **kwargs) -> List[str]:
    return _run(prompt, "off")


def generate_v15(prompt: str, **kwargs) -> List[str]:
    return _run(prompt, "v15")


def generate_v16(prompt: str, **kwargs) -> List[str]:
    return _run(prompt, "v16")
