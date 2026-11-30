#!/usr/bin/env bash
# Run ai_kucharka.convert in the background with the .venv environment and output files
# Additional arguments are passed to it, e.g. ./convert.sh --config configs/company123.toml ZAK001
cd "$(dirname "$0")"
nohup .venv/bin/python -u -m ai_kucharka.convert "$@" > output.log 2> error.log &
echo "Running in background (PID $!), output in output.log and error.log"
