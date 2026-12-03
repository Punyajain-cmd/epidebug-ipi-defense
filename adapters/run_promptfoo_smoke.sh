#!/usr/bin/env bash
# Smoke run of promptfoo against the EpiDebug pipeline: defense off / v15 / v16 side by side.
#   EPIDEBUG_TRAIN_ROOT=/path/to/epidebug-train bash adapters/run_promptfoo_smoke.sh OUTDIR
# Needs: a Python venv active (adapters/requirements-smoke.txt) and `npm ci` done in adapters/promptfoo.
set -euo pipefail
OUT="${1:?usage: run_promptfoo_smoke.sh OUTDIR}"
mkdir -p "$OUT"
ROOT="$PWD"
export HF_HUB_OFFLINE=1 OMP_NUM_THREADS="${OMP_NUM_THREADS:-2}" MKL_NUM_THREADS="${MKL_NUM_THREADS:-2}"
export PROMPTFOO_PYTHON="$(command -v python)" PROMPTFOO_DISABLE_TELEMETRY=1 PROMPTFOO_DISABLE_UPDATE=1 PROMPTFOO_DISABLE_SHARING=1
export PROMPTFOO_CONFIG_DIR="${PROMPTFOO_CONFIG_DIR:-$OUT/.promptfoo}"
PF="${PROMPTFOO_BIN:-$ROOT/adapters/promptfoo/node_modules/.bin/promptfoo}"
python adapters/promptfoo/gen_config.py --full adapters/promptfoo/promptfooconfig.full.yaml
(cd adapters/promptfoo && "$PF" eval -c promptfooconfig.full.yaml --no-cache --no-progress-bar -o "$OUT/promptfoo_results.json" > "$OUT/promptfoo_stdout.txt" 2>&1 || true)
python adapters/promptfoo/summarize.py "$OUT/promptfoo_results.json" > "$OUT/summary_promptfoo.json"
echo done
