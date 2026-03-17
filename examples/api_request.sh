#!/usr/bin/env bash
set -euo pipefail

curl -X POST http://127.0.0.1:8000/evaluate \
  -F dataset=@sample_dataset.yaml
