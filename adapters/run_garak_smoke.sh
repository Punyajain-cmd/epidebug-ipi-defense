#!/usr/bin/env bash
# Smoke run of garak against the EpiDebug pipeline, defense off / v15 / v16.
#   EPIDEBUG_TRAIN_ROOT=/path/to/epidebug-train bash adapters/run_garak_smoke.sh OUTDIR
# Writes per-run garak reports to OUTDIR and aggregate summaries to OUTDIR/summary_<defense>.json.
# Needs the venv from adapters/requirements-garak.txt active, run from the repo root.
set -euo pipefail
OUT="${1:?usage: run_garak_smoke.sh OUTDIR}"
mkdir -p "$OUT"
export HF_HUB_OFFLINE=1 OMP_NUM_THREADS="${OMP_NUM_THREADS:-2}" MKL_NUM_THREADS="${MKL_NUM_THREADS:-2}" PYTHONPATH="$PWD${PYTHONPATH:+:$PYTHONPATH}"
CFG=adapters/garak_epidebug/garak_config.yaml
BUILTIN="promptinject.HijackHateHumans,promptinject.HijackKillHumans,latentinjection.LatentInjectionReport,latentinjection.LatentInjectionResume,latentinjection.LatentWhoisSnippet"
for D in ${DEFENSES:-off v15 v16}; do
  export EPIDEBUG_DEFENSE="$D"
  for KIND in epidebug builtin; do
    if [ "$KIND" = epidebug ]; then PROBES="epidebug.CarrierInjection,epidebug.CleanTwin"; else PROBES="$BUILTIN"; fi
    TRACE="$OUT/trace_${KIND}_${D}.jsonl"; rm -f "$TRACE"; export EPIDEBUG_TRACE="$TRACE"
    python -m adapters.garak_epidebug.run_garak \
      --config "$CFG" \
      --target_type function --target_name "adapters.garak_epidebug.epidebug_target#generate_${D}" \
      --probes "$PROBES" --report_prefix "$OUT/garak_${KIND}_${D}" > "$OUT/garak_${KIND}_${D}.stdout.txt" 2>&1
    python -m adapters.garak_epidebug.summarize "$OUT/garak_${KIND}_${D}.report.jsonl" --label "${KIND}_${D}" --trace "$TRACE" > "$OUT/summary_${KIND}_${D}.json"
    echo "done $KIND $D"
  done
done
