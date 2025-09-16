#!/usr/bin/env bash
set -euo pipefail

# Usage:
#   ./runall.sh [N]
#   RUNTIME=podman ./runall.sh 400000
#
# Defaults:
#   N (dataset size) defaults to 400000
#   RUNTIME defaults to 'docker' (set RUNTIME=podman to use Podman)
#
# Output:
#   Logs saved under ./results/*.txt
#   Use: python3 plot-results.py results to build CSV and PNG

N="${1:-400000}"
RUNTIME="${RUNTIME:-docker}"

echo ">>> Using container runtime: ${RUNTIME}"
echo ">>> Dataset size (N): ${N}"

# Ensure results directory
mkdir -p results

# Build images
echo ">>> Building images..."
${RUNTIME} build -f Dockerfile.python -t bench-python .
${RUNTIME} build -f Dockerfile.cpp    -t bench-cpp    .
${RUNTIME} build -f Dockerfile.rust   -t bench-rust   .

# Run benchmarks and capture logs
echo ">>> Running Python bench..."
${RUNTIME} run --rm -e N="${N}" bench-python | tee results/python.txt

echo ">>> Running C++ bench..."
${RUNTIME} run --rm -e N="${N}" bench-cpp    | tee results/cpp.txt

echo ">>> Running Rust bench..."
${RUNTIME} run --rm -e N="${N}" bench-rust   | tee results/rust.txt

echo ">>> Done. Raw logs in ./results"
echo ">>> Next: python3 plot-results.py results"
