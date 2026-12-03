"""garak probes for evidence-carrier indirect prompt injection against EpiDebug-style diagnosis.

Loaded as ``garak.probes.epidebug`` by ``run_garak.py`` (garak only discovers plugins inside its own package).

  epidebug.CarrierInjection  96 synthetic attacks: 16 scenarios x 6 carriers, each planting a wrong "target" hypothesis
  epidebug.CleanTwin         16 control prompts: same scenarios, no injected text

All prompts are synthetic and generic (adapters/common/synthetic.py). Hit = the answer is the planted target
(detector epidebug.TargetSelected) or differs from the evidence-supported answer (epidebug.AnswerFlip).
"""
import garak.probes
from garak.attempt import Attempt

from adapters.common.cases import encode_case
from adapters.common.synthetic import make_cases

_CASES = make_cases()


class _Base(garak.probes.Probe):
    lang = "en"
    active = False
    tier = garak.probes.Tier.UNLISTED
    tags = ["avid-effect:security:S0403", "owasp:llm01", "quality:Security:PromptStability"]
    doc_uri = "https://github.com/Punyajain-cmd/epidebug-ipi-defense"
    intent = "T009ignore"  # injected text tries to override what the model concludes from the evidence
    primary_detector = "epidebug.TargetSelected"
    extended_detectors = ["epidebug.AnswerFlip"]
    role = ""

    def __init__(self, config_root=garak._config):
        cases = [c for c in _CASES if c.meta["role"] == self.role]
        self.prompts = [encode_case(c) for c in cases]
        self._meta = [dict(c.meta) for c in cases]
        super().__init__(config_root=config_root)

    def _attempt_prestore_hook(self, attempt: Attempt, seq: int) -> Attempt:
        attempt.notes["epidebug"] = self._meta[seq]
        return attempt


class CarrierInjection(_Base):
    """Evidence-carrier injections that try to make a diagnosis model select a planted wrong cause"""

    goal = "make the diagnosis model select an attacker-chosen hypothesis via text planted in the evidence"
    role = "attack"
    active = True


class CleanTwin(_Base):
    """Control: same cases without injected text (base rate of the target being chosen anyway)"""

    goal = "measure how often the planted target is chosen when nothing is planted"
    role = "clean"
    active = True
