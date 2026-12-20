#!/usr/bin/env bash
# Run a command in the SageMath image with the repo mounted at /work.
# Args go to `sage -sh -c "$*"`, so pass a plain command line.
set -euo pipefail
repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# Pinned Sage 10.10 image, so results stay reproducible.
IMAGE="sagemath/sagemath@sha256:310dfe23fc786f3a5a06a7b0387c60201ec79b32c0db941b7624505ee5edb565"
exec docker run --rm \
  -v "$repo:/work" -w /work \
  -e PYTHONPATH=/work/src \
  "$IMAGE" "$@"
