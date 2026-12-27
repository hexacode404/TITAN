#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/engine/src"
file=nn-f12a5c2e781c.nnue
hash=f12a5c2e781cc2a11751a2773ecf4be9eb5e83b0c6512e03df6b971bda76c982
if [[ ! -f "$file" ]]; then
  tmp=$(mktemp ./network.XXXXXXXX)
  trap 'rm -f "$tmp"' EXIT
  curl --retry 3 -fsSL "https://media.githubusercontent.com/media/official-stockfish/networks/master/$file" -o "$tmp" ||
    curl --retry 3 -fsSL "https://tests.stockfishchess.org/api/nn/$file" -o "$tmp"
  echo "$hash  $tmp" | sha256sum -c -
  mv "$tmp" "$file"
fi
echo "$hash  $file" | sha256sum -c -
CXXFLAGS="-fconstexpr-ops-limit=500000000" make -j"${JOBS:-2}" build ARCH="${ARCH:-x86-64}" COMP=gcc
cp stockfish ../../titan
