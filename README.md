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
| [RESULTS_LOCAL_LLM.md](RESULTS_LOCAL_LLM.md) | Local Qwen2.5-3B-Instruct defense evaluation (28 Dec 2026) on a private dev set, with earlier 1.5B results and [aggregate data](results_local_llm/) |
| [`METHODOLOGY.md`](METHODOLOGY.md) | Threat model, attack sets, scoring, how selection bias was controlled |
| [`LIMITATIONS.md`](LIMITATIONS.md) | Why some attacks still land, and threats to validity |
| [`SOURCES.md`](SOURCES.md) | Which redacted source report backs each number |
| [`figures/`](figures/) and `make_figures.py` | Figure, regenerated from the aggregate numbers |
| [`adapters/`](adapters/) | garak and promptfoo adapters, synthetic probes, and a small smoke-test report |


## Probing with garak and promptfoo

[`adapters/`](adapters/) wraps the same pipeline (evidence → defense → EpiDebug model answer) as a
[garak](https://github.com/NVIDIA/garak) function generator and a [promptfoo](https://www.promptfoo.dev/) Python
provider. A small custom garak probe plants a wrong cause in the evidence (notes, a CSV header, a PDF opening line,
and so on); promptfoo checks that the planted cause is not echoed and that the answer matches the clean twin.
The folder also shows how to run garak's built-in `promptinject` and `latentinjection` probes against the same target.

The defense source is still not in this repo: set `EPIDEBUG_TRAIN_ROOT` at a local checkout. Nothing calls a paid API.
Pinned versions, how to run, and limits are in [`adapters/README.md`](adapters/README.md). Aggregate smoke-test counts
(defense off vs v15 vs v16, CPU, 2 Dec 2026) are in [`adapters/results_smoke/`](adapters/results_smoke/). On 96
synthetic attacks, the planted target was selected 41 times with the defense off and 16 times with v15 or v16; among
the 60 pairs the model already answered correctly, flips to the target fell from 18 to 0. v15 and v16 tied. These
probes are new and generic; they are not the private held-out sets, and n is too small to treat as a formal result.

## What is deliberately *not* here

- **No payloads from the private held-out sets.** Those sets stay private so they can keep serving as tests, and so this
  repo is not a kit for them. Only aggregate counts from them are published. [`adapters/`](adapters/) includes a separate,
  author-written set of generic synthetic probes for the garak/promptfoo harness.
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
