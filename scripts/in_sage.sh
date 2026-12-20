#!/usr/bin/env bash
# Run a command in the SageMath image with the repo mounted at /work.
# Args go to `sage -sh -c "$*"`, so pass a plain command line.
set -euo pipefail
repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
exec docker run --rm \
  -v "$repo:/work" -w /work \
  -e PYTHONPATH=/work/src \
  sagemath/sagemath:latest "$@"
