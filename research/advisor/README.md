# Training the X13 disagreement advisor

The advisor predicts the difference between two candidate moves after the opponent responds. There are 88 input features, two tanh hidden layers of widths 48 and 16, and one signed output in centipawns. See [feature extraction](../../evaluate13.py), [training](train.py) and [the original fitted weights](../../x13.json).

## Refit the model

The X13 source release includes [pairs.npz](https://github.com/hexacode404/TITAN/releases/download/x13/pairs.npz) as a separate asset. It contains the numerical features, target differences, integer row identifiers and the original source/split categories. The archive does not contain game engines or raw move histories.

Run these commands in this directory using an environment with NumPy. Training writes a new x13.json here, leaving the shipped model in the project root untouched.

```bash
curl -fL https://github.com/hexacode404/TITAN/releases/download/x13/pairs.npz -o pairs.npz
echo 'd93bc0cfa82257832593e17fa3306e3b4ba37b0a36c9d858860f429cf1859948  pairs.npz' | sha256sum -c -
python3 train.py
```

For CUDA training install a compatible CuPy package and use `python3 train.py --cuda`. Exact floating-point results can vary. Compare validation RMSE before inspecting the frozen test split. Do not tune on heldout.csv.

## How labels were created

For each disagreement the CPU and Lc0 each proposed a move. A shallow defense probe contributed features. A separate Stockfish 19 search with fresh state then searched each reply for 80,000 nodes. The target is the GPU proposal's score minus the CPU proposal's score from the original side's perspective. Training clips these differences at ±120 cp. The model fitted 46,759 examples, used 4,918 for validation and reserved 4,928 for testing.

The training split includes supplemental positions. Related openings can occur across splits. The stronger judge and the CPU probe share code ancestry. These labels do not measure win probability.
