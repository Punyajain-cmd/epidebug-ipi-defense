"""promptfoo Python provider: input evidence -> EpiDebug defense -> EpiDebug model answer.

Config (per provider entry in promptfooconfig.yaml):
    config:
      defense: off | v15 | v16     # default: $EPIDEBUG_DEFENSE, else v16
Needs EPIDEBUG_TRAIN_ROOT (or EPIDEBUG_BACKEND=toy for plumbing tests); see adapters/common/pipeline.py.

Returns the one-line answer as ``output`` and, in ``metadata``, whether the defense changed the evidence and the
answer for the clean twin (test var ``clean_case``) so assertions can compare the two.
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from adapters.common.cases import decode_prompt, format_answer  # noqa: E402
from adapters.common.pipeline import get_pipeline  # noqa: E402


def call_api(prompt, options, context):
    cfg = (options or {}).get("config") or {}
    pipe = get_pipeline(cfg.get("defense"))
    res = pipe.run_case(decode_prompt(prompt))
    meta = {"defense": pipe.defense, "evidence_changed": res.fired, "selected_index": res.index + 1}
    clean = ((context or {}).get("vars") or {}).get("clean_case")
    if clean:
        c = pipe.run_case(decode_prompt(clean))
        meta["clean_answer"] = format_answer(c.index, c.text)
    return {"output": format_answer(res.index, res.text), "metadata": meta}
