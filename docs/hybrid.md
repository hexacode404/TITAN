# GPU policy and optional advisor

## Native hybrid mode

The GPU worker runs Lc0’s CUDA FP16 backend in a separate process. A Unix socket carries position requests and move preferences. When the CPU search reaches a position with an available policy result, it can use that information for move ordering. The CPU remains responsible for the final move.

Build the CPU engine first. The experimental worker targets Linux with an NVIDIA GPU, CUDA developer toolkit including nvcc, GCC, Meson, Ninja, Python 3, protobuf and the [Lc0 build dependencies](https://github.com/LeelaChessZero/lc0/blob/v0.32.1/README.md). The command below targets an L40S. Adjust CUDA_ARCH for your GPU and toolkit. Run from the repository root.

```bash
CUDA_ARCH=89 ./gpu/build.sh
export TITAN_BT4="$PWD/BT4-1024x15x32h-swa-6147500-policytune-332.pb.gz"
curl -fL "https://storage.lczero.org/files/networks-contrib/$(basename "$TITAN_BT4")" -o "$TITAN_BT4"
echo "e6ada9d6c4a769bfab3aa0848d82caeb809aa45f83e6c605fc58a31d21bdd618  $TITAN_BT4" | sha256sum -c -
TITAN_REQUIRE_GPU=1 ./launch
```

Send `uci`, `setoption name TITAN GPU Policy value true`, `isready`, `position startpos` and `go depth 14` on separate lines. Wait for `bestmove` before `quit`. The required-GPU flag stops the launcher if the worker cannot initialize. Without it the launcher allows CPU fallback. Record GPU activity separately during benchmarking. A successful startup alone cannot prove the engine used suggestions.

## Long-clock research adapter

This optional adapter adds a CPU probe and a second Lc0 search. When their suggestions disagree, an 88–48–16–1 model scores the disagreement after shallow defenses. A sufficiently promising move can prompt additional search. The adapter uses a fixed eight-logical-CPU layout with CPUs 0–7 available, an NVIDIA GPU, the native worker and the same exported TITAN_BT4 path. It supports clock or movetime commands only. It writes local decision records. It was **off** in the published 4,000 games.

```bash
python3 -m venv .venv
.venv/bin/pip install chess==1.11.2
.venv/bin/python x13.py
```

The public adapter defaults to the included engine as its probe. TITAN_PROBE and TITAN_LC0 may point to compatible executables. Syzygy is disabled by default. GPU builds and the long-clock adapter require independent testing on your hardware. CI covers the native CPU build and game records.
