"""Replay every game and verify published counts. Run from any directory."""
from pathlib import Path
from collections import Counter
import chess.pgn

ROOT = Path(__file__).resolve().parents[1] / "benchmarks"
EXPECTED = {
    "start-cpu": (32, 950, 18),
    "start-gpu": (20, 959, 21),
    "book-cpu": (263, 557, 180),
    "book-gpu": (214, 577, 209),
}

def verify(group, expected, openings):
    tally = Counter()
    pairs = set()
    with (ROOT / (group + ".pgn")).open(encoding="utf-8") as stream:
        while (game := chess.pgn.read_game(stream)) is not None:
            h = game.headers
            pair = int(h["Pair"])
            assert 1 <= pair <= 500 and not game.errors, h
            assert {h["White"], h["Black"]} == {"TITAN", "Stockfish19"}, h
            assert h["TimeControl"] == "8+0.05" and h["Event"] == "TITAN X13 " + group, h
            assert (pair, h["White"]) not in pairs, h
            pairs.add((pair, h["White"]))
            start = game.board()
            expected_fen = openings[pair-1] if group.startswith("book") else chess.STARTING_FEN
            assert start == chess.Board(expected_fen), h
            final = game.end().board()
            assert final.ply() - start.ply() == int(h["PlyCount"]), h
            result = h["Result"]
            if final.is_game_over():
                assert result == final.result(), h
            score = {"1-0": 1, "1/2-1/2": 0, "0-1": -1}[result]
            tally[score if h["White"] == "TITAN" else -score] += 1
    counts = tuple(tally[i] for i in (1, 0, -1))
    print(group, counts, flush=True)
    assert len(pairs) == 1000 and counts == expected, group

if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without Python optimization so assertions are active")
    positions = (ROOT / "book.epd").read_text().splitlines()
    assert len(set(positions)) == len(positions) == 500
    for name, counts in EXPECTED.items():
        verify(name, counts, positions)
