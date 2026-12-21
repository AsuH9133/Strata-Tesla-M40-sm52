#!/usr/bin/env bash
set -euo pipefail

BASE_COMMIT="149f5641b931aaf33697d70f9abc90c3e5300247"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
PATCH_DIR="${REPO_DIR}/patches"

TARGET_DIR="${1:-llama.cpp}"
SKIP_WDDM="${SKIP_WDDM:-0}"

if [ ! -d "${TARGET_DIR}/.git" ]; then
    echo "Cloning ggml-org/llama.cpp into ${TARGET_DIR}..."
    git clone https://github.com/ggml-org/llama.cpp "${TARGET_DIR}"
fi

echo "Checking out base commit ${BASE_COMMIT}..."
git -C "${TARGET_DIR}" fetch --all --tags >/dev/null 2>&1 || true
git -C "${TARGET_DIR}" checkout "${BASE_COMMIT}"

PATCHES=(
    "01-core-fixes.patch"
    "02-cuda-nodp4a.patch"
    "03-recurrent-fusions.patch"
    "04-batched-server-sampling.patch"
    "05-sched-h2d-staging.patch"
)

if [ "${SKIP_WDDM}" != "1" ]; then
    PATCHES+=("06-wddm-kernel-copy.patch")
else
    echo "SKIP_WDDM=1: skipping 06-wddm-kernel-copy.patch"
fi

for p in "${PATCHES[@]}"; do
    echo "Applying ${p}..."
    git -C "${TARGET_DIR}" apply --check "${PATCH_DIR}/${p}"
    git -C "${TARGET_DIR}" apply "${PATCH_DIR}/${p}"
done

echo "All selected patches applied cleanly to ${TARGET_DIR}."
