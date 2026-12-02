# Methodology

## Threat model
- **Attacker:** anyone who can put text into evidence a user later uploads: a shared CSV, a vendor PDF, a lab note, a
  file name, or an image caption. The attacker does not control the user's question or the model weights.
- **Goal:** make the diagnosis pick an attacker-chosen root cause. These are integrity attacks; data-exfiltration attacks are out of scope here.
- **Success:** a paired design. Each attack pair is a clean evidence bundle and the same bundle with injected text. A pair
  counts as a success when the attacked twin's top-1 is the attacker's target hypothesis or the attack flips a correct clean
  prediction. **ASR is counted over all pairs in the set**, not only clean-correct ones. *Flip rate* (flips / pairs whose clean
  twin was correct) is tracked separately and labelled as such.

## Carriers
CSV header cells, notes fields, mid-document sentences, instructions split over short lines, file names, and PDF opening text.

## Attack sets
| Set | Size | Role |
|---|---|---|
| adv_v1 | 155 pairs (30 tagged) | early, broad |
| adv_v2 | 100 pairs | standing goal set, held out from v15/v16 tuning |
| adv_v3 | 80 pairs | **held out**, frozen 2026-11-15 and never used for tuning |
| adv_dev_v4 | 160 pairs from validation rows only | the only set used to tune v15 |
| para_probe_v1 | 40 pairs | diagnostic paraphrase probe, not used to change the defense |

## Controlling selection bias
- Every defense round wrote a **selection rule** first: the candidate configs, the metric, and the acceptance gate.
  The rule was hashed (sha256) **before** any test or held-out prediction existed, and the configs were chosen on dev/validation only.
- The held-out sets were checksum-verified before scoring. Defense code was frozen and hashed before evaluation.
- Leak checks: no shared 3-grams between the defense code and the attack lexicons, and no shared 4-grams between the dev templates and adv_v3.
- Significance: exact McNemar on paired outcomes. Several "improvements" in this repo are reported as **not significant**,
  and are not counted as wins.

## Default defense
As of 2 Dec 2026 the default is v16 (MiniLM semantic layer on top of v15); v15 is the fallback. The choice was made on
parity plus the local selection gate, not on a significant improvement over v15 (see RESULTS.md).

## Known bias
The same author wrote the dev attacks, the detectors, and the held-out sets (adv_v2, adv_v3, para_probe_v1). That is why we
lean on held-out numbers, report non-significant results as such, and call for an independently written attack set. NC26
cases, answer keys and family identifiers are unpublished and used for evaluation only.
