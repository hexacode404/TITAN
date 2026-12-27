# Replaying the 4,000-game experiment

The two questions were whether the GPU policy helps from the standard position and whether it helps when the starting position is deliberately unbalanced. Each group used 500 two-game blocks with colors reversed, for 1,000 games per mode. The GPU and CPU configurations shared the same 500 preset positions.

## Check the results

From the repository root, run the following commands.

```bash
python3 -m venv .venv
.venv/bin/pip install chess==1.11.2
.venv/bin/python tools/verify.py
```

The verifier checks PGN parsing, board histories, starting positions, pair IDs, colors, move counts, automatic terminal results and totals. PGNs alone cannot verify hardware, engine configuration or every claimed draw.

## Archived settings

- Fastchess, 8 seconds per side plus 50 ms per move. No evaluation-based adjudication. Fresh process per pair, normal game reset between colors.
- Stockfish 19 at skill 20, strength limiting disabled. Each engine used two threads, 128 MiB hash, 20 ms move overhead, pondering off and identical five-piece Syzygy settings. TITAN draw aversion was zero.
- G6e.2xlarge hosts with NVIDIA L40S. Up to four simultaneous games per host, two assigned vCPUs per board. The GPU worker shared the CPU allocation and GPU contention was possible. GPU mode received additional hardware.
- Standard games started at move one. [Preset FENs](book.epd) came from Stefan Pohl’s UHO_2022_8mvs_+110_+119, with a seeded sample of 500 distinct positions. See [CC0](CC0.txt).
- The GPU service initialized before the scored clocks began. An earlier setup attempt timed out during initialization and was excluded before scoring began. No scored game ended on time.
- Only the native engine with and without its asynchronous policy played. The Python disagreement advisor was excluded.

## Paired uncertainty

Reported 95% intervals use 20,000 bootstrap resamples of 500 blocks. GPU differences retain the four games of each matched block. Repeated starts and shared machines can introduce correlations.

| Group | CPU score | GPU score | GPU minus CPU, percentage points |
|---|---:|---:|---:|
| Standard | 50.70% [50.00, 51.40] | 49.95% [49.35, 50.60] | −0.75 [−1.70, +0.15] |
| Preset | 54.15% [52.70, 55.60] | 50.25% [48.70, 51.75] | −3.90 [−5.90, −1.90] |

These are historical project measurements. The public build has portable path changes and is not certified byte-identical to the tournament build. The historical binary hashes below identify what played.

```text
48d2032bfad128a971d03712e60320f74ab8d37c8a601a1a0a47bb702c892752  TITAN X13
224e95b7c4e5644c2eb302bf10480f8d3c47238a77e9f75656912a4f19b1dde8  Stockfish 19
c639f8c2b1a5d840e29ef1bf08eb95b6c8818843b88a9e6d5ca81b27b3a241fa  GPU worker
```
