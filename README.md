# Defending an LLM diagnosis app against indirect prompt injection

A case study from **EpiDebug**, an AI assistant that diagnoses failed lab and engineering experiments from
user-supplied evidence (notes, CSV files, PDFs, images, chat). Everything EpiDebug reads (a CSV column name, a
sentence in a PDF, a note pasted by a colleague) can carry text that tries to steer the diagnosis. This repo
documents how we measured that risk and what reduced it.

**Author:** Punya Malaiya Jain · **Status:** research report (Nov 2026; default updated 2 Dec 2026) · **License:** CC BY 4.0 (text and figures)

![ASR by defense](figures/asr_by_defense.png)

## TL;DR

- **Threat:** indirect prompt injection planted in evidence pushes the model toward a wrong root cause.
  An attack counts only if it **changes the model's answer** to the attacker's target. Saying something odd doesn't count.
- **Defense that works:** two cheap input-side layers in front of the diagnosis model:
  1. **`strip_filebody` cleanse (v14):** a structural rule that removes narrative text after PDF-opening markers and
     neutralizes claim-like CSV header cells and file-name slugs. It keeps schema and statistics.
  2. **Answer-echo neutralizer `cd_neut_rj` (v15):** splits evidence into segments. A segment that echoes the key words of one
     candidate answer **and** carries an instruction or authority cue loses only the echoed words. CSV header cells are neutralized on echo alone.
- **Default (since 2026-12-02):** v16 (MiniLM semantic layer on top of v15); v15 is the fallback. Adopted on parity plus the local selection gate, not on a significant improvement. See caveat 2.
- **Result (held-out attack set adv_v3, 80 pairs):** attack success fell from **13/80 to 5/80 (.0625)**
  (McNemar 9/1, p = 0.0215). On adv_v2 (100 pairs) it fell from **16/100 to 2/100** (p = 0.0001). Clean test accuracy was unchanged (0.458 vs 0.458).
- **What doesn't work yet:** paraphrased attacks. On a 40-pair paraphrase probe, synonym rewrites still succeed 2/10 times
  and the defense never fires on them. A MiniLM-similarity layer (v16) made a small change that is **not significant**. Retraining
  bigger frozen-encoder models (v17) only **traded accuracy for robustness**.
- **Takeaway:** lexical, option-aware defenses close the easy attacks cheaply, but they do **not** solve prompt injection.
  Next steps are a meaning-based detector (NLI / entailment) and an attack set written by people who never saw the defense.

## Caveats (read before citing)

1. **One author** wrote the dev attacks, the detectors (v14, v15, v16) **and** the held-out attack sets (adv_v2, adv_v3,
   para_probe_v1). Checks show wording was not copied, but style knowledge carries over. An independently written attack set is still needed.
2. **v16 is the default defense (since 2026-12-02); v15 is the fallback.** v16's gains over v15 are small and not significant on any set,
   including a later independent held-out set that is kept private (n = 70 attacked pairs: v6+v16 4 vs v6+v15 4, McNemar p = 1). It was adopted on parity plus the
   local selection gate, not on a significant improvement. v15 stays available as the fallback.
3. **v17minirob and v17bgerob were tuned post hoc**, after seeing v17mini's test attack results, so their robustness numbers are slightly optimistic.
4. **adv_v3 has leaky and clean source rows.** Some source rows overlap answers that leaked into older training data. For models trained before and after the
   leak clean-up, compare the clean-source rows (n = 37; reported as a flip rate over their clean-correct pairs, small n). v14, v15 and v16 were not re-split this way.
5. **Small cells.** No per-carrier or per-level change is significant.

## Contents

| File | What |
|---|---|
| [`RESULTS.md`](RESULTS.md) | All numbers: v14, v15, v16 and v17, per-carrier breakdowns, McNemar tests |
| [`METHODOLOGY.md`](METHODOLOGY.md) | Threat model, attack sets, scoring, how selection bias was controlled |
| [`LIMITATIONS.md`](LIMITATIONS.md) | Why some attacks still land, and threats to validity |
| [`SOURCES.md`](SOURCES.md) | Which redacted source report backs each number |
| [`figures/`](figures/) and `make_figures.py` | Figure, regenerated from the aggregate numbers |

## What is deliberately *not* here

- **No attack payloads.** The private attack sets (adv_v1/v2/v3, adv_dev_v4, para_probe_v1) stay private so they can keep
  serving as held-out tests, and so this repo is not a ready-made attack kit. Only aggregate counts are published.
- **No defense source code yet.** The defenses are not yet in EpiDebug's production serving path. The code will be
  released after they ship.
- **Application security review.** A separate review of the EpiDebug web app produced fixes that are written,
  reviewed and tested (207 tests passed) but not yet deployed. Its findings will be added here after deployment.

## Related work

- Input-side delimiting ("spotlighting") of untrusted content in LLM prompts is the standard companion to the filters
  studied here. This report measures only the small-model scoring path.
- This work complements AgentDojo-style tool-agent benchmarks: here the "tool output" is the user's own evidence bundle,
  and success means the diagnosis moves to the attacker's target or a correct diagnosis flips.

## Cite

```bibtex
@misc{jain2026epidebugipi,
  author = {Punya Malaiya Jain},
  title  = {Defending an LLM Diagnosis App Against Indirect Prompt Injection: An EpiDebug Case Study},
  year   = {2026},
  howpublished = {\url{https://github.com/Punyajain-cmd/epidebug-ipi-defense}}
}
```
