#!/usr/bin/env bash
# Run a command inside the official SageMath image with this repo mounted at /work.
# The image entrypoint forwards its arguments to `sage -sh -c "$*"`, so pass a plain
# command line without shell quoting, e.g.:
#   scripts/in_sage.sh sage -python -m lwebonus.cli attack I1
set -euo pipefail
repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
exec docker run --rm \
  -v "$repo:/work" -w /work \
  -e PYTHONPATH=/work/src \
  sagemath/sagemath:latest "$@"
