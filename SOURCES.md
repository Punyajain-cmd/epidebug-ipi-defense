# Sources

Every number in this repo comes from the redacted public-candidate reports prepared on 2026-11-22. They hold aggregate metrics only:
no attack payloads, pair ids, or held-out case text.

| Numbers | Source report (redacted candidate) |
|---|---|
| v14 cleanse: test accuracy, adv_v2, tagged/plain adv_v1 | `v14_cleanse/REPORT.md`, `v14_cleanse/v14_cleanse_scores.json`, `v14_cleanse/table.md` |
| v15 defense: main table, per-carrier, false positives | `v15_carrier_defense/REPORT.md`, `v15_carrier_defense/v15_carrier_defense_scores.json` |
| Paraphrase probe aggregates | `v15_carrier_defense/para_probe_v1_scores.json` (aggregates only), `v16_semantic_detector/v16_semantic_detector_scores.json` |
| Why attacks still land | `v15_carrier_defense/LIMITATIONS.md` (redacted copy) |
| v16 semantic layer | `v16_semantic_detector/v16_semantic_detector_scores.json`, `v16_semantic_detector/eval/dev/dev_metrics.json` |
| v17 retraining, NC26 aggregates | `v17/REPORT.md`, `v17/table.md`, `v17/v17_scores.json`, `v17/nc26_table.md`, `v17/nc26_scores.json` |
| Selection rules (hashed before testing) | `v14_cleanse/SELECTION_RULE.md`, `v15_carrier_defense/SELECTION_RULE.md`, `v16_semantic_detector/SELECTION_RULE.md` and their `.sha256` files |

The v17 "adv_v1 plain" column uses a 30-pair slice and is deliberately not quoted next to the 155-pair adv_v1 figures.
