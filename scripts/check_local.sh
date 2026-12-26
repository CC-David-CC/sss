#!/usr/bin/env bash
# Run from the checkout on a local CPU. Never launch training or use a GPU.
set -euo pipefail
cd "$(dirname "$0")/.."
python_bin=${PYTHON:-python3}
export PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES=""
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
unset PYTHONOPTIMIZE
if [[ $# -gt 1 || (${1:-} != "" && ${1:-} != --packets) ]]; then
    echo "usage: scripts/check_local.sh [--packets]" >&2
    exit 2
fi
"$python_bin" --version
"$python_bin" -B -m unittest discover -s sss_tests -p 'test_*.py'
"$python_bin" -B -m unittest sss_integration.test_native_completion_recovery
"$python_bin" -B -m sss tree --json >/dev/null
"$python_bin" -B -m tools.residual.audit_levels
if [[ ${1:-} == --packets ]]; then
    "$python_bin" -B -m unittest sss_integration/test_dnpa_*.py sss_integration.test_ascii_t3_lookup
fi
