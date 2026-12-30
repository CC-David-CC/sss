#!/usr/bin/env bash
# Local software checks only. Model scores come from separate evaluations.
set -euo pipefail
cd "$(dirname "$0")/.."
python_bin=${PYTHON:-python3}
export PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES=""
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
unset PYTHONOPTIMIZE
packets=no
bw=no
for option in "$@"; do
    case "$option" in
        --packets) packets=yes ;;
        --bw-action) bw=yes ;;
        *) echo "usage: scripts/check_local.sh [--packets] [--bw-action]" >&2; exit 2 ;;
    esac
done
if [[ $bw == yes || -n ${SSS_BW_ACTION_MODEL:-} ]]; then
    if [[ ! -f ${SSS_BW_ACTION_MODEL:-} ]]; then
        echo "Set SSS_BW_ACTION_MODEL to the qualified local MiniCPM GGUF for --bw-action" >&2
        exit 2
    fi
    bw=yes
fi
"$python_bin" --version
echo "Core software tests for all models, including session lesson grading"
"$python_bin" -B -m unittest discover -s sss_tests -t . -p 'test_*.py'
echo "Recovery tests and historical data audit"
"$python_bin" -B -m unittest sss_integration.test_native_completion_recovery
"$python_bin" -B -m sss tree --json >/dev/null
"$python_bin" -B -m tools.residual.audit_levels
if [[ $packets == yes ]]; then
    echo "CPU packet and checkpoint adapter tests"
    "$python_bin" -B -m unittest sss_integration/test_dnpa_*.py sss_integration.test_ascii_t3_lookup sss_integration/test_structured_*.py sss_integration.test_session_lessons_t3 sss_integration.test_reader_transfer sss_integration.test_story_dialogue sss_integration.test_move_dialogue
fi
if [[ $bw == yes ]]; then
    echo "MiniCPM tokenizer and BranchWrite export integration"
    "$python_bin" -B -m unittest sss_integration.test_bw_action_practice
else
    echo "MiniCPM export integration unmeasured. Use --bw-action with its local dependencies."
fi
echo "Software checks complete. No model proficiency scores were assigned."
