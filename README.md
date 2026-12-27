![TITAN X13 — Can a GPU help a chess engine choose a better move?](docs/titan.png)

[![Verify](https://github.com/hexacode404/TITAN/actions/workflows/check.yml/badge.svg)](https://github.com/hexacode404/TITAN/actions/workflows/check.yml)
[![License](https://img.shields.io/badge/license-GPLv3-ceff55)](LICENSE)
[![Game records](https://img.shields.io/badge/PGNs-4%2C000-111411)](benchmarks)

**TITAN X13 is a Stockfish-derived chess engine for testing how CPU search and GPU move suggestions work together.** The CPU searches the position. While it thinks, a second process uses Leela Chess Zero to suggest which moves deserve attention. If a suggestion arrives late, the search may have moved on.

We played 4,000 short games against Stockfish 19. **The CPU-only configuration scored higher in both groups.** Can you get useful GPU suggestions into the search early enough to change that?

**[How X13 was built →](HISTORY.md)**  ·  144,000 positions screened  ·  4,928 held-out decisions  ·  4,000 tournament games

[Build the engine](#play-on-linux) · [Read the experiment](benchmarks/README.md) · [Explore GPU mode](docs/hybrid.md) · [Contribute](CONTRIBUTING.md)

## The scorecard

Each row is 1,000 games at **8 seconds + 0.05 seconds per move**. Click a configuration to open its game records.

| Starting position | TITAN mode | Wins | Draws | Losses | Score |
|---|---|---:|---:|---:|---:|
| Standard | [CPU](benchmarks/start-cpu.pgn) | 32 | 950 | 18 | **50.70%** |
| Standard | [CPU + GPU](benchmarks/start-gpu.pgn) | 20 | 959 | 21 | 49.95% |
| Preset | [CPU](benchmarks/book-cpu.pgn) | 263 | 557 | 180 | **54.15%** |
| Preset | [CPU + GPU](benchmarks/book-gpu.pgn) | 214 | 577 | 209 | 50.25% |

A draw earns half a point. Preset positions deliberately favor one side. Both engines played each position in both colors. The standard-start GPU difference was within statistical uncertainty. These results do not establish general superiority over Stockfish or predict rapid or classical performance. The optional long-clock advisor was disabled throughout.

## Play on Linux

Use Linux x86-64 with a recent GCC, GNU Make, Bash, Git and curl. Ubuntu 24.04 is the CI target. The first build downloads and verifies a 132 MiB Stockfish NNUE network.

```bash
git clone https://github.com/hexacode404/TITAN.git
cd TITAN
./build.sh
./titan
```

Paste these commands into the engine prompt. Wait for `bestmove`, then enter `quit`.

```text
uci
setoption name TITAN GPU Policy value false
isready
position startpos moves e2e4 e7e5
go depth 12
```

You can also select the resulting `titan` executable in a UCI chess GUI. For a CPU-only game, disable **TITAN GPU Policy**. No Python, GPU or online service is needed to play after building.

## Where to start reading

| File | What to look for |
|---|---|
| [Search](engine/src/search.cpp) | How search orders moves and tests alternatives |
| [Policy cache](engine/src/policy_cache.h) | When the engine requests and consumes GPU suggestions |
| [GPU worker](gpu/worker.cc) | How Lc0 scores positions and returns candidate moves |
| [Advisor](x13.py) | How a separate model handles disagreements on longer clocks |
| [Verification](tools/verify.py) | Replay the records and recalculate the scores |

If you want to see the next benchmark, **star the repository** and watch [development issues](https://github.com/hexacode404/TITAN/issues). Independent test results are especially welcome.

## Credits and license

TITAN is a derivative of [Stockfish](https://github.com/official-stockfish/Stockfish). The GPU path uses [Leela Chess Zero](https://github.com/LeelaChessZero/lc0). Thanks to the [Stockfish contributors](engine/AUTHORS), the Lc0 community and the opening-suite authors. See [provenance and modifications](NOTICE.md) and the [GNU GPL v3](LICENSE). Neither upstream project endorses this experiment.
