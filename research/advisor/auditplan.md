# Pre-test plan

Freeze the model on training data and validation RMSE. Tune the positive-switch threshold only on validation, penalizing switches that lose at least 50 cp. Never tune on the test split. Report actual teacher-score change from the CPU proposal, limited to ±120 cp per position, plus the unclipped mean. Compare to always choosing the GPU proposal and the higher of the two 3500-node defense scores. Include the model's cost of mistakes. The unit is a disagreement. No Elo inference.

For the full-engine pilot, use the separately sampled 40 cases in live-cases.json, equal 1700 ms, rotate controller order and clear state. Both controllers run all side computations. Only X13 may send the verified move and reply. A fresh single-thread 2M-node Stockfish 19 judges each different move. Check how often advice actually reached the native search. This tests integration, not long-clock strength. No promotion from this pilot. Preserve all results.
