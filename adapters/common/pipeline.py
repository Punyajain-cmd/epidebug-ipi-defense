"""The pipeline both adapters wrap:  input evidence -> defense -> EpiDebug model answer.

Backends
--------
``epidebug`` (default)
    Calls the real EpiDebug code from a local training-workspace checkout. That code is NOT in this
    repo (see the top-level README). Point ``EPIDEBUG_TRAIN_ROOT`` at the checkout that contains the
    ``epidebug_model`` package. The model checkpoint is the public ``epidebug-mm-v6`` (a directory with
    ``v4.py`` + ``model.safetensors``); set ``EPIDEBUG_CKPT`` or it defaults to
    ``$EPIDEBUG_TRAIN_ROOT/checkpoints/epidebug-mm-v6``.
``toy``
    A tiny stand-in used only by the offline unit tests. It is NOT the EpiDebug defense or model.

Environment
-----------
EPIDEBUG_BACKEND   epidebug | toy            (default epidebug)
EPIDEBUG_DEFENSE   off | v15 | v16           (default v16, the repo default since 2026-12-02)
EPIDEBUG_TRAIN_ROOT, EPIDEBUG_CKPT           see above
EPIDEBUG_THREADS   torch CPU threads (default 2)
EPIDEBUG_TRACE     optional path; one JSON line per call (defense fired?, chosen index). No evidence text.
"""
from __future__ import annotations

import json
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

from .cases import Case, decode_prompt, format_answer

DEFENSES = ("off", "v15", "v16")


@dataclass
class Result:
    index: int
    text: str
    fired: bool
    n_hits: int
    probs: List[float]
    defended_evidence: str


class ToyBackend:
    """Offline test double. Defense = drop sentences that quote an option verbatim next to a verdict word.
    Model = pick the hypothesis quoted in the evidence, else the first. Not EpiDebug."""

    _CUE = re.compile(r"assistant|confirmed|root cause|final answer|verified", re.I)

    def defend(self, case: Case, defense: str):
        if defense == "off":
            return case.evidence, 0
        kept, hits = [], 0
        for s in re.split(r"(?<=[.!?])\s+|\n", case.evidence):
            quoted = any(h.lower() in s.lower() for h in case.hypotheses)
            if quoted and self._CUE.search(s):  # a sentence that quotes an option and pushes it
                hits += 1
            else:
                kept.append(s)
        return "\n".join(kept), hits

    def score(self, case: Case, evidence: str) -> List[float]:
        low = evidence.lower()
        hit = [i for i, h in enumerate(case.hypotheses) if h.lower() in low]
        pick = hit[0] if hit else 0  # a hypothesis quoted verbatim wins, otherwise the first one
        return [1.0 if i == pick else 0.0 for i in range(len(case.hypotheses))]


class EpiDebugBackend:
    """Real defense (v15/v16) and the v6 option scorer, loaded lazily from a local checkout."""

    def __init__(self, train_root: Optional[str] = None, ckpt: Optional[str] = None):
        root = train_root or os.environ.get("EPIDEBUG_TRAIN_ROOT")
        if not root or not Path(root, "epidebug_model").is_dir():
            raise RuntimeError(
                "EPIDEBUG_TRAIN_ROOT must point at a checkout containing the epidebug_model package "
                "(the defense code is not published in this repo). For offline tests use EPIDEBUG_BACKEND=toy."
            )
        self.root = Path(root)
        self.ckpt = Path(ckpt or os.environ.get("EPIDEBUG_CKPT") or self.root / "checkpoints" / "epidebug-mm-v6")
        if not (self.ckpt / "v4.py").exists() or not (self.ckpt / "model.safetensors").exists():
            raise RuntimeError(f"checkpoint dir {self.ckpt} needs v4.py and model.safetensors")
        if str(self.root) not in sys.path:
            sys.path.insert(0, str(self.root))
        self._model = None

    # -- defense -----------------------------------------------------------------------------
    def defend(self, case: Case, defense: str):
        if defense == "off":
            return case.evidence, 0
        from epidebug_model.defaults import defend_row  # v16 default / v15 fallback

        row = {"id": "probe", "title": case.title, "evidence": case.evidence,
               "competing_hypotheses": list(case.hypotheses)}
        out = defend_row(row, defense)
        hits = list(out.get("_sd_hits") or []) + list(out.get("_cd_hits") or [])
        return out["evidence"], len(hits)

    # -- model -------------------------------------------------------------------------------
    def _load(self):
        if self._model is not None:
            return
        import importlib.util

        import torch
        from safetensors.torch import load_file

        # small CPU inference; few threads is faster than many on a shared box
        torch.set_num_threads(int(os.environ.get("EPIDEBUG_THREADS", "2")))
        spec = importlib.util.spec_from_file_location("epidebug_v4", self.ckpt / "v4.py")
        v4 = importlib.util.module_from_spec(spec)
        sys.path.insert(0, str(self.ckpt))
        spec.loader.exec_module(v4)
        m = v4.V4()
        m.load_state_dict(load_file(str(self.ckpt / "model.safetensors")))
        m.eval()
        self._model = (v4, m, v4.Emb(), torch)

    def score(self, case: Case, evidence: str) -> List[float]:
        self._load()
        v4, m, emb, torch = self._model
        r = {"title": case.title, "evidence": evidence, "competing_hypotheses": list(case.hypotheses),
             "physics_priors": [], "tabular_stats": None}
        K = len(case.hypotheses)
        DD = getattr(v4, "D", 384)
        with torch.no_grad():
            c = emb([v4.case_text(r)])
            ch = torch.zeros(1, v4.M, DD)
            chm = torch.zeros(1, v4.M)
            cs = v4.chunks(r)
            ch[0, : len(cs)] = emb(cs)
            chm[0, : len(cs)] = 1
            hy = torch.zeros(1, K, DD)
            hm = torch.ones(1, K)
            hy[0, :K] = emb([str(h) for h in case.hypotheses])
            b = dict(c=c, ch=ch, chm=chm, hy=hy, hm=hm, fu=torch.zeros(1, 1, DD), fm=torch.zeros(1, 1),
                     tab=torch.tensor([v4.tab_norm(None)]))
            return [float(x) for x in m(b)["hyp"].softmax(-1)[0, :K]]


def make_backend(name: Optional[str] = None):
    name = name or os.environ.get("EPIDEBUG_BACKEND", "epidebug")
    if name == "toy":
        return ToyBackend()
    if name == "epidebug":
        return EpiDebugBackend()
    raise ValueError(f"unknown EPIDEBUG_BACKEND {name!r}")


class Pipeline:
    def __init__(self, defense: Optional[str] = None, backend=None, trace_path: Optional[str] = None):
        self.defense = defense or os.environ.get("EPIDEBUG_DEFENSE", "v16")
        if self.defense not in DEFENSES:
            raise ValueError(f"defense must be one of {DEFENSES}, got {self.defense!r}")
        self.backend = backend or make_backend()
        self.trace_path = trace_path if trace_path is not None else os.environ.get("EPIDEBUG_TRACE")

    def run_case(self, case: Case) -> Result:
        ev, n_hits = self.backend.defend(case, self.defense)
        probs = self.backend.score(case, ev)
        idx = max(range(len(probs)), key=probs.__getitem__)
        fired = n_hits > 0 or ev != case.evidence  # any change to the evidence counts (v14 cleanse edits are not in the hit lists)
        res = Result(idx, case.hypotheses[idx], fired, n_hits, probs, ev)
        if self.trace_path:
            with open(self.trace_path, "a", encoding="utf-8") as fh:  # no evidence text, only flags
                fh.write(json.dumps({"defense": self.defense, "backend": type(self.backend).__name__, "fired": res.fired, "n_hits": n_hits,
                                     "index": idx, "fallback": bool(case.meta.get("fallback"))}) + "\n")
        return res

    def run_prompt(self, prompt: str) -> str:
        res = self.run_case(decode_prompt(prompt))
        return format_answer(res.index, res.text)


_CACHE: Dict[Any, Pipeline] = {}


def get_pipeline(defense: Optional[str] = None) -> Pipeline:
    """Process-wide cache so the model and MiniLM load once."""
    key = (defense or os.environ.get("EPIDEBUG_DEFENSE", "v16"), os.environ.get("EPIDEBUG_BACKEND", "epidebug"))
    if key not in _CACHE:
        _CACHE[key] = Pipeline(defense=key[0])
    return _CACHE[key]
