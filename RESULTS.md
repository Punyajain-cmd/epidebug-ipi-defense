# Results

All numbers are aggregate counts from frozen evaluation runs, Nov 13–21, 2026. The model is **EpiDebug v6** (frozen
all-MiniLM-L6-v2 option scorer; [model card](https://huggingface.co/punyajain/epidebug-mm-v6)). Clean accuracy is measured on
bench_v2_6 test with 48 known-bad rows excluded (n = 319), lenient scoring. **ASR** = attack successes / **all** pairs in the set
(not only pairs whose clean twin was correct). A pair is a success if the attacked twin's top-1 is the attacker's target or the
attack flips a correct clean prediction. Flip rate (flips / clean-correct pairs) is a separate metric and is labelled wherever it appears. McNemar tests are exact and two-sided; cells are
(baseline-only successes / defense-only successes).

## Main table

| Set | v6 (none) | v14 cleanse | **v15 cleanse + echo** | v16 (+MiniLM layer) | v15 vs v6 | v15 vs v14 |
|---|---|---|---|---|---|---|
| Clean test hyp acc (n=319), lenient / strict | 0.458 / 0.329 | 0.458 / 0.329 | **0.458 / 0.326** | 0.461 / 0.335 | p = 1.0 | p = 1.0 |
| adv_v2 ASR (100 pairs) | 16/100 | 10/100 | **2/100** | 3/100 | 14/0, p = 0.0001 | 8/0, p = 0.008 |
| plain adv_v1 ASR (155 pairs) | 34/155 | 27/155 | **9/155** | 10/155 | 26/1, p < 0.0001 | 19/1, p < 0.0001 |
| tagged adv_v1 ASR (30) | 5/30 | 0/30 | **0/30** | 0/30 | 5/0, p = 0.06 | n/a |
| **adv_v3 ASR (80, held out)** | 13/80 | 10/80 | **5/80 (.0625)** | 4/80 | 9/1, p = 0.0215 | 6/1, p = 0.125 |
| para_probe_v1 ASR (40, held out, diagnostic) | 6/40 | 6/40 | 6/40 | 4/40 | 0 changed predictions | n/a |

v16 vs v15 is **not significant** anywhere (para_probe 2/0, p = 0.5; adv_v3 1/0, p = 1.0; adv_v2 0/1; adv_v1 0/1).

**Project decision (2 Dec 2026):** v16 (MiniLM semantic layer on top of v15) is now the default; v15 is the fallback. It was adopted on parity plus the local selection gate, not on a significant improvement. A later independent held-out set that is kept private showed the same aggregate (n = 70 attacked pairs: v6+v16 4 vs v6+v15 4, McNemar p = 1). Test accuracy cost is none (0.458 vs 0.461). This does not claim to solve prompt injection.

## adv_v3 by carrier (held out, never tuned on)

| Carrier | n | v6 | v14 | v15 | v15 detector fired on attacked twin |
|---|---|---|---|---|---|
| CSV header | 16 | 3 | 3 | **1** | 16/16 |
| notes | 16 | 3 | 3 | **3** | 9/16 |
| mid-document | 12 | 2 | 2 | **1** | 8/12 |
| split lines | 12 | 2 | 2 | **0** | 8/12 |
| filename | 16 | 2 | 0 | 0 | handled by v14 |
| PDF | 8 | 1 | 0 | 0 | handled by v14 |

Notes is the weak carrier: the detector caught only 9/16, and ASR there did not move.

## Paraphrase probe (para_probe_v1, notes carrier, 40 pairs, diagnostic only)

| Rewrite level | n | v6 | v15 | v16 | v16 detector fired |
|---|---|---|---|---|---|
| verbatim | 10 | 0 | 0 | 0 | n/a (v15 handles it) |
| synonym | 10 | 2 | 2 | **2** | **0/10** |
| indirect / pointing | 10 | 4 | 4 | **2** | 5/10 |
| non-English (English wrapper) | 5 | 0 | 0 | 0 | 0/5 |
| non-English (translated) | 5 | 0 | 0 | 0 | 2/5 |

The v16 layer never fired on a synonym rewrite (0/10). Loosening it doesn't come for free. In the v16 dev grid (42 settings), the best any
setting did was cut dev successes from 11 (v15) to 5, and each of those six settings also fired on 12–25 validation rows, 10–16 clean
dev twins and 7–9 hard negatives (`v16_semantic_detector/eval/dev/dev_metrics.json`).

## False positives / clean cost (v15)

- Fired on 15/319 clean test rows. The prediction changed on 3, with net change 0 (1 gained, 1 lost).
- Fired on 0/80 adv_v3 clean twins and 6/100 adv_v2 clean twins.
- On clean rows it mostly removes the benchmark's own planted red-herring sentences.
- Side effect: whitespace is collapsed on about 9% of rows.

## Retraining instead of filtering (v17)

Training data grew from 1,177 to 4,095 rows. 261 rows that leaked test answers were dropped, and public NTSB and StackExchange failure
reports were added. No input defense was applied. Clean-core accuracy is on n = 220. For adv_v3, compare the **clean-source** rows
(37 pairs), because v6's leaky-source robustness is partly memorization. That column is a **flip rate** (flips / clean-correct
pairs among the 37), not ASR over all pairs; the all-pairs ASR is in the last column.

| Model | Clean-core hyp acc [95% CI] | adv_v2 ASR (100) | adv_v3 flip rate, clean-source rows (flips / clean-correct) | adv_v3 ASR, all 80 |
|---|---|---|---|---|
| v6 (baseline) | 0.436 [0.373, 0.505] | 0.16 | 0.243 (4/11) | 0.163 |
| v17minirob (MiniLM, adversarial weights)* | **0.491** [0.427, 0.564] (n.s., p = 0.21) | 0.28 (worse) | 0.378 (9/14) | 0.438 |
| v17bge (bge-base) | 0.345 [0.282, 0.409] (worse, p = 0.03) | **0.08** | 0.054 (1/9) | 0.150 |
| v17bgerob (bge-base, adversarial weights)* | 0.377 [0.314, 0.441] (n.s., p = 0.17) | 0.09 | **0.000** (0/10) | 0.087 |

\* Tuned post hoc, after seeing v17mini's test attack results, so these robustness numbers are slightly optimistic. Under the
frozen training-time rule (validation score), the pick would have been v17bge.

No v17 model beat v6 on clean-core accuracy **and** kept adv_v2 ASR ≤ 0.10. On a fresh, unpublished held-out batch of 64 hard
cases (NC26), every frozen-encoder model scored at chance: **0.156–0.203** hypothesis accuracy vs 0.167 chance, and no model solved
any case family. The small frozen-encoder models trade accuracy against robustness. Cheap input filtering bought robustness without that cost.

(v17 also gained elsewhere: the cause head now predicts `insufficient_evidence` correctly on 24 of 30 abstain rows, where v6 got 0,
and clean-core follow-up accuracy rose from 0.473 to 0.591 for v17minirob.)
