# How TITAN X13 was built

**One design question shaped X13.** If a neural engine suggests a different move while the CPU is already thinking, when should that suggestion interrupt the search?

The dates below come from the development archive. The public Git history begins with a source import on 27 December 2026. Subsequent commits restore the evidence in stages. They record when the material was published, not when the original experiments ran.

## 22 December 2026 · Finding disagreements

Twelve L40S workers screened **144,000 positions**. The CPU probe searched 1,800 nodes and Lc0 searched 48. They agreed on 87,394 positions. One position lacked a usable continuation. That left 56,605 scored disagreements. For each candidate, a 3,500-node reply search supplied features about the defense. A fresh Stockfish 19 search then examined each reply at 80,000 nodes to generate the label.

[Experiment plan and test positions](https://github.com/hexacode404/TITAN/commit/8552cf2) · [Feature code](evaluate13.py)

## 22 December · Training the advisor

We trained a small network to predict the difference in evaluation between the moves. The 88 inputs include changes in the search score and whether the proposed move gives check. Validation selected epoch 8 with an error of 32.57 centipawns RMSE.

[Training commit](https://github.com/hexacode404/TITAN/commit/0855f7c) · [Refit it yourself](research/advisor/README.md) · [Original log](research/advisor/training.txt)

## 22 December · The baseline that mattered

The advisor chose the GPU proposal in **4,609 of 4,928** held-out disagreements. How much did it help compared with a simpler rule?

| Alternative | Mean change in teacher score from using X13 |
|---|---:|
| Keep the shallow CPU proposal | +23.19 cp |
| Choose the higher shallow defense score | +3.61 cp |
| Always take the GPU proposal | −0.06 cp |

Always choosing the GPU proposal essentially tied the learned rule. The first row alone would have overstated the benefit. Each comparison clips score changes to ±120 cp. Run `python3 tools/check_advisor.py` to check the means from the archived predictions.

[Evaluation commit](https://github.com/hexacode404/TITAN/commit/bf7e6d0) · [Predictions](research/advisor/heldout.csv) · [Uncertainty estimates](research/advisor/intervals.json)

## 22 December · Getting advice into a live search

A [search identifier](engine/src/x13.h) ties a suggestion to one position. The [UCI handler](engine/src/uci.cpp) accepts a move and predicted reply. The [search loop](engine/src/search.cpp) can then reconsider the suggestion between iterations. The archived tests cover invalid hints, stale identifiers, root move restrictions and duplicate moves.

In the 40-position pilot, 22 turns reached neural comparison, 19 reached verification and two hints were accepted. **Both accepted hints ended in the same final move as the control.** Three positions produced different moves, all without accepted hints. Parallel search can diverge on its own. Eleven pilot boards also appeared in the offline test, so this was an integration check.

[Native tests commit](https://github.com/hexacode404/TITAN/commit/a7219b6) · [Pilot counts](research/search/integration.json) · [Root ordering log](research/search/ordering.txt)

## 25 December · Testing the native GPU policy

The 4,000-game tournament isolated a different question. Does the native asynchronous GPU policy help under an eight-second clock? The separate long-clock advisor stayed off. From standard starts CPU scored 50.70% and CPU plus GPU scored 49.95%. The difference was within uncertainty. On the preset suite the GPU configuration scored 3.90 percentage points lower.

[All four PGNs and protocol](benchmarks/README.md) · [Replay verifier](tools/verify.py)

## 27 December · Public source

[Source import](https://github.com/hexacode404/TITAN/commit/58c87bd) · [Current checks](https://github.com/hexacode404/TITAN/actions) · [Contribution guide](CONTRIBUTING.md)

The next measurement we want is the fraction of suggestions that arrive in time, influence move ordering and ultimately change the chosen move. That would help separate the quality of advice from the cost of collecting it.
