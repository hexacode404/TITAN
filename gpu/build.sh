#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export PATH="/usr/local/cuda/bin:$PATH"
src="$PWD/lc0-src"
rev=fd71a2d921b689c5f479d3227c3806c8e272d9c5
if [[ ! -d "$src" ]]; then
  git clone --no-checkout https://github.com/LeelaChessZero/lc0.git "$src"
  git -C "$src" checkout --detach "$rev"
fi
test "$(git -C "$src" rev-parse HEAD)" = "$rev"
git -C "$src" submodule update --init --recursive
export LC_BUILD="$src/build/release"
meson setup "$LC_BUILD" "$src" --buildtype=release -Dgtest=false -Dplain_cuda=true -Dcudnn=false -Dblas=false -Donnx=false -Dcc_cuda="${CUDA_ARCH:-89}"
meson compile -C "$LC_BUILD" -j "${JOBS:-2}"
python3 link.py
cp policy ../policy
cp "$LC_BUILD/lc0" ../lc0
