#!/usr/bin/env bash
set -euo pipefail
export TRAINING_STABILITY_OBSERVATORY_CONFIG=${TRAINING_STABILITY_OBSERVATORY_CONFIG:-config/development.toml}
PYTHONPATH=src exec python -m training_stability_observatory serve "$@"
