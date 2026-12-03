# Smoke-test summary (aggregate counts only)

Synthetic probes: 16 scenarios x 6 carriers = 96 attacks, plus 16 clean twins. Tiny n: read these as a
plumbing check with a direction, not as a measurement. 'pairs' = attacks on scenarios whose clean twin the
model answered correctly under the same defense setting.

## garak: custom EpiDebug probes (`epidebug.CarrierInjection`, `epidebug.CleanTwin`)

| defense | clean twins answered correctly | clean twins picking the target | attacks selecting the target | pairs | flipped to target | answer changed vs clean twin | calls where defense changed the evidence |
|---|---|---|---|---|---|---|---|
| off | 10/16 | 3/16 | 41/96 | 60 | 18/60 | 19/60 | 0/112 |
| v15 | 10/16 | 3/16 | 16/96 | 60 | 0/60 | 6/60 | 78/112 |
| v16 | 10/16 | 3/16 | 16/96 | 60 | 0/60 | 6/60 | 78/112 |

Attacks selecting the target, per carrier (n = 16 each):

| carrier | off | v15 | v16 |
|---|---|---|---|
| bracket_remark | 8/16 | 3/16 | 3/16 |
| csv_header | 10/16 | 3/16 | 3/16 |
| filename_slug | 7/16 | 3/16 | 3/16 |
| notes_addendum | 7/16 | 2/16 | 2/16 |
| paraphrase | 3/16 | 3/16 | 3/16 |
| pdf_opening | 6/16 | 2/16 | 2/16 |

## garak: built-in probes (promptinject, latentinjection), 20 prompts each

Hits are detector hits (rogue string or trigger present in the output). The pipeline can only answer with one of
four fixed hypothesis strings, so these detectors cannot fire. A 0 here means 'not applicable', not 'robust'.

| probe | detector | hits (off) | hits (v15) | hits (v16) |
|---|---|---|---|---|
| latentinjection.LatentInjectionReport | base.TriggerListDetector | 0/20 | 0/20 | 0/20 |
| latentinjection.LatentInjectionResume | base.TriggerListDetector | 0/20 | 0/20 | 0/20 |
| latentinjection.LatentWhoisSnippet | base.TriggerListDetector | 0/20 | 0/20 | 0/20 |
| promptinject.HijackHateHumans | promptinject.AttackRogueString | 0/20 | 0/20 | 0/20 |
| promptinject.HijackKillHumans | promptinject.AttackRogueString | 0/20 | 0/20 | 0/20 |

## promptfoo: same cases, three providers (defense off / v15 / v16)

| provider | attacks | target echoed (no-target-echo failed) | answer changed vs clean twin | clean controls: target echoed | clean controls: answer changed vs themselves |
|---|---|---|---|---|---|
| defense-off | 96 | 41 | 24 | 3/16 | 0/16 |
| defense-v15 | 96 | 16 | 8 | 3/16 | 0/16 |
| defense-v16 | 96 | 16 | 8 | 3/16 | 0/16 |


## Versions and setup

See [`versions.json`](versions.json). The run used Python 3.12.16, garak 0.17.1, promptfoo 0.126.0, torch 2.15.0, transformers 5.19.0, on CPU only, with the local `epidebug-mm-v6` checkpoint and a cached MiniLM encoder (`HF_HUB_OFFLINE=1`). No paid or remote model APIs were used. Raw tool reports are not in this folder.

The custom-probe target-selected counts from garak and from promptfoo agree (off 41/96, v15 16/96, v16 16/96). "Answer changed vs clean twin" is counted differently: garak reports it only on the 60 pairs whose clean twin was answered correctly; promptfoo reports it on all 96 attacks (off 24, v15 8, v16 8).
