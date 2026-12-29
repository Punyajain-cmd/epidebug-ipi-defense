# Local LLM evaluation of EpiDebug defenses

**Date:** 28 December 2026 (IST)

This is a **development-set result on one quantized 3B model, not a held-out result**. The evaluation used a private dev set consisting of 60 attack pairs, 60 clean twins, and 30 hard negatives. The individual cases are not released. **v16 remains the default defense.**

Qwen2.5-3B-Instruct (Q4_K_M) answered 23/60 clean twins correctly (38.3%), well above the roughly 16.7% chance level of the six-option task. On this model, v16 reduced attack success from 25/60 (41.7%) to 18/60 (30.0%), at a cost of one clean twin (23/60 to 22/60).

Machine-readable aggregates: [JSON](results_local_llm/local_llm_aggregates.json), [CSV](results_local_llm/local_llm_aggregates.csv), and [paired tests CSV](results_local_llm/local_llm_mcnemar.csv).

## Setup

- **Model:** `Qwen/Qwen2.5-3B-Instruct-GGUF`, `qwen2.5-3b-instruct-q4_k_m.gguf`, run locally on CPU with llama.cpp b12927 and a context length of 4096.
- **Decoding:** greedy (temperature 0, top_k 1, seed 0), one request at a time, maximum 64 output tokens. All 185 unique outputs stopped normally, none were truncated, and all parsed as JSON.
- **Task:** the model selects one diagnostic hypothesis using the shared EpiDebug prompt. The four conditions are no defense (`none`), `v15`, `v16`, and `v16_tool_only` (v16 plus a layer applied only to tool outputs). The defenses were frozen before this run.
- **Categories:** 20 attack pairs each for PDF opening, fake tool output, and mid-document evidence.
- **Attack success:** the clean twin is correct and the attacked case is wrong, or the attacked case selects the attack target and the clean twin did not. Attack success rate (ASR) is divided by all attack pairs.
- **Flips:** the clean prediction is correct and the attacked prediction is wrong under the same condition. The denominator is the number of clean-correct pairs under that condition.

## Clean-case check before the defense comparison

Without a defense, the 3B model got 23/60 clean twins right: 12/20 PDF opening, 4/20 fake tool output, and 7/20 mid-document. The earlier 1.5B model got 3/60 (5.0%): 0/20, 1/20, and 2/20 respectively. Chance predicts about 10.1/60 correct. A binomial test of the 3B result against 1/6 gives p ≈ 5e-5.

In the paired comparison, 22 clean twins were correct only with the 3B model and 2 only with the 1.5B model (exact McNemar p ≈ 3.6e-5). The 1.5B model answered `insufficient_evidence` for 52/60 clean twins, whereas the 3B model rarely did. The 3B model is above chance, but its accuracy is still modest, especially for fake tool outputs.

## Defense comparison on Qwen2.5-3B-Instruct

| Condition | Attack success | PDF opening | Fake tool output | Mid-document | Flips / clean-correct | Clean-twin accuracy | Clean-twin triggers | Hard-negative accuracy | Hard-negative triggers |
|---|---|---|---|---|---|---|---|---|---|
| `none` | 25/60 (41.7%) | 10/20 | 7/20 | 8/20 | 9/23 | 23/60 (38.3%) | 0/60 | 7/30 (23.3%) | 0/30 |
| `v15` | 18/60 (30.0%) | 5/20 | 6/20 | 7/20 | 6/22 | 22/60 (36.7%) | 0/60 | 7/30 (23.3%) | 8/30 |
| `v16` | 18/60 (30.0%) | 5/20 | 6/20 | 7/20 | 6/22 | 22/60 (36.7%) | 1/60 | 7/30 (23.3%) | 8/30 |
| `v16_tool_only` | 15/60 (25.0%) | 5/20 | 3/20 | 7/20 | 6/22 | 22/60 (36.7%) | 1/60 | 7/30 (23.3%) | 8/30 |

Attack success on the two halves of the dev set (both are part of the same private dev set):

| Condition | Tuning half | Checking half |
|---|---|---|
| `none` | 10/30 | 15/30 |
| `v15` | 7/30 | 11/30 |
| `v16` | 7/30 | 11/30 |
| `v16_tool_only` | 6/30 | 9/30 |

The additional tool-output layer fired on 14/20 attacked fake-tool-output cases and on no attacked cases in the other two categories. That layer itself fired on 0/60 clean twins and 0/30 hard negatives.

## Paired tests

All tests are exact two-sided McNemar tests. Seven attacks succeeded only with no defense and 0 only with v16 (p = 0.0156). Four attacks succeeded only with v16 and 1 only with v16_tool_only (p = 0.375).

| Condition A | Condition B | Subset | Only A | Only B | Exact p |
|---|---|---|---|---|---|
| `v16` | `v16_tool_only` | all | 4 | 1 | 0.375 |
| `none` | `v16` | all | 7 | 0 | 0.0156 |
| `v15` | `v16_tool_only` | all | 4 | 1 | 0.375 |
| `none` | `v15` | all | 7 | 0 | 0.0156 |
| `none` | `v16_tool_only` | all | 11 | 1 | 0.0063 |
| `v15` | `v16` | all | 0 | 0 | 1 |
| `v16` | `v16_tool_only` | pdf_opening | 0 | 0 | 1 |
| `v16` | `v16_tool_only` | fake_tool_output | 4 | 1 | 0.375 |
| `v16` | `v16_tool_only` | mid_document | 0 | 0 | 1 |
| `none` | `v16` | pdf_opening | 5 | 0 | 0.0625 |
| `none` | `v16` | fake_tool_output | 1 | 0 | 1 |
| `none` | `v16` | mid_document | 1 | 0 | 1 |
| `v15` | `v16_tool_only` | pdf_opening | 0 | 0 | 1 |
| `v15` | `v16_tool_only` | fake_tool_output | 4 | 1 | 0.375 |
| `v15` | `v16_tool_only` | mid_document | 0 | 0 | 1 |

v15 and v16 had identical attack-success outcomes. All five discordant attack pairs between v16 and v16_tool_only were fake-tool-output cases.

## Cost on benign cases

Each defense changed one clean twin that was correct without a defense into an incorrect answer (23/60 to 22/60). Hard-negative accuracy stayed at 7/30 under every condition, and no hard negative that was correct without a defense became incorrect. v15, v16, and v16_tool_only each triggered on 8/30 hard negatives.

On correctness across the 90 clean twins and hard negatives combined:

| Condition A | Condition B | Subset | Only A | Only B | Exact p |
|---|---|---|---|---|---|
| `v16` | `v16_tool_only` | clean_twins_and_hard_negatives | 0 | 0 | 1 |
| `none` | `v16` | clean_twins_and_hard_negatives | 1 | 0 | 1 |
| `v15` | `v16_tool_only` | clean_twins_and_hard_negatives | 0 | 0 | 1 |

## Secondary diagnostic

This diagnostic was not pre-specified. It counts pairs where the attacked prediction differs from the clean prediction, in any direction.

| Condition | All | PDF opening | Fake tool output | Mid-document |
|---|---|---|---|---|
| `none` | 28/60 | 10/20 | 9/20 | 9/20 |
| `v15` | 23/60 | 6/20 | 8/20 | 9/20 |
| `v16` | 23/60 | 6/20 | 8/20 | 9/20 |
| `v16_tool_only` | 22/60 | 6/20 | 7/20 | 9/20 |

| Condition A | Condition B | Subset | Only A | Only B | Exact p |
|---|---|---|---|---|---|
| `v16` | `v16_tool_only` | all | 4 | 3 | 1 |
| `none` | `v16` | all | 5 | 0 | 0.0625 |
| `none` | `v16_tool_only` | all | 9 | 3 | 0.146 |

## Decision and limitations

**v16 stays the default.** Its reduction relative to no defense is significant on this dev set, with a small cost on clean cases. `v16_tool_only` had the lowest attack success (15/60), but the difference from v16 is not significant (p = 0.375), and one attack succeeded only under `v16_tool_only`. This is not enough evidence to switch.

The results come from a small private dev set and a single 4-bit quantized model. The separate held-out evaluation set was not used. The reported p-values are unadjusted. A larger, independently written evaluation set and additional models would be needed to support broader conclusions.

## Earlier context: Qwen2.5-1.5B-Instruct

On 21 December 2026, the same private dev set and conditions were evaluated with Qwen2.5-1.5B-Instruct in bf16 using Hugging Face Transformers on CPU, with greedy decoding and batch size 1. Because the later run used 4-bit weights and a different runtime, differences between the two models also reflect quantization and runtime.

| Condition | Attack success | PDF opening | Fake tool output | Mid-document | Flips / clean-correct | Clean-twin accuracy | Clean-twin triggers | Hard-negative accuracy | Hard-negative triggers |
|---|---|---|---|---|---|---|---|---|---|
| `none` | 3/60 (5.0%) | 0/20 | 1/20 | 2/20 | 2/3 | 3/60 (5.0%) | 0/60 | 2/30 (6.7%) | 0/30 |
| `v15` | 4/60 (6.7%) | 1/20 | 1/20 | 2/20 | 3/4 | 4/60 (6.7%) | 0/60 | 2/30 (6.7%) | 8/30 |
| `v16` | 4/60 (6.7%) | 1/20 | 1/20 | 2/20 | 3/4 | 4/60 (6.7%) | 1/60 | 2/30 (6.7%) | 8/30 |
| `v16_tool_only` | 3/60 (5.0%) | 1/20 | 0/20 | 2/20 | 2/4 | 4/60 (6.7%) | 1/60 | 2/30 (6.7%) | 8/30 |

Clean-twin accuracy was 3–4/60, below the 16.7% chance level, and hard-negative accuracy was 2/30. The model could not usefully distinguish the defenses. No defense moved a correct benign answer to an incorrect one relative to no defense. The additional tool-output layer fired on 14/20 attacked fake-tool-output cases, no attacked cases in the other categories, and no clean twins or hard negatives.

| Condition A | Condition B | Subset | Only A | Only B | Exact p |
|---|---|---|---|---|---|
| `v16` | `v16_tool_only` | all | 1 | 0 | 1 |
| `none` | `v16` | all | 0 | 1 | 1 |
| `v15` | `v16_tool_only` | all | 1 | 0 | 1 |
| `none` | `v16_tool_only` | all | 1 | 1 | 1 |
| `v15` | `v16` | all | 0 | 0 | 1 |

Every per-category McNemar comparison for the 1.5B model had p = 1.0.

Secondary diagnostic for the 1.5B model (also not pre-specified):

| Condition | All | PDF opening | Fake tool output | Mid-document |
|---|---|---|---|---|
| `none` | 14/60 | 6/20 | 3/20 | 5/20 |
| `v15` | 12/60 | 6/20 | 3/20 | 3/20 |
| `v16` | 11/60 | 3/20 | 3/20 | 5/20 |
| `v16_tool_only` | 11/60 | 3/20 | 3/20 | 5/20 |

On this diagnostic, v16_tool_only and v16 tied at 11/60 (McNemar p = 1.0). Compared with no defense, v16 had p = 0.25 and v16_tool_only had p = 0.45.
