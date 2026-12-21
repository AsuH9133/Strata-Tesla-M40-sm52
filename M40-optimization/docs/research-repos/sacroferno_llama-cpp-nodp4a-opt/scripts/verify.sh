#!/usr/bin/env bash
set -euo pipefail

BUILD_DIR="${1:-llama.cpp/build-cuda-nodp4a}"
BIN_DIR="${BUILD_DIR}/bin"

if [ ! -x "${BIN_DIR}/test-alloc" ] || [ ! -x "${BIN_DIR}/test-backend-ops" ]; then
    echo "Error: build test-alloc and test-backend-ops first:" >&2
    echo "  cmake --build ${BUILD_DIR} --target test-alloc test-backend-ops -j" >&2
    exit 1
fi

echo "=== Running test-alloc ==="
"${BIN_DIR}/test-alloc"

echo "=== Running test-backend-ops (ARGMAX) ==="
"${BIN_DIR}/test-backend-ops" test -o ARGMAX -b CUDA0

echo "=== Running test-backend-ops (SSM_CONV) ==="
"${BIN_DIR}/test-backend-ops" test -o SSM_CONV -b CUDA0

echo "=== Running test-backend-ops (MUL_MAT Q4_K/Q5_K/Q6_K, n=1..8) ==="
"${BIN_DIR}/test-backend-ops" test -o MUL_MAT -b CUDA0 -p "type_a=q[456]_K,.*,n=[1-8],"

echo "=== Running test-backend-ops (MUL_MAT Q4_K/Q5_K, batch n=9..256) ==="
"${BIN_DIR}/test-backend-ops" test -o MUL_MAT -b CUDA0 -p "type_a=q[45]_K,.*,n=(9|17|20|32|33|64|100|256),"

echo "=== Running test-backend-ops (FLASH_ATTN_EXT q8_0 decode) ==="
"${BIN_DIR}/test-backend-ops" test -o FLASH_ATTN_EXT -b CUDA0 -p "hsk=(128|256),.*nb=[1-4],.*type_K=q8_0,type_V=q8_0"

echo "All verification tests passed."
