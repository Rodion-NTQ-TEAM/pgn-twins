"""Report PGN games with identical starting positions and main lines."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import chess.pgn


def inspect(files):
    groups = {}
    total = 0
    empty = 0
    for path in files:
        with path.open(encoding="utf-8-sig") as source:
            number = 0
            while (game := chess.pgn.read_game(source)) is not None:
                number += 1
                total += 1
                if game.errors:
                    raise ValueError(f"{path}, game {number}: {game.errors[0]}")
                moves = " ".join(move.uci() for move in game.mainline_moves())
                if not moves:
                    empty += 1
                    continue
                board = game.board()
                position = " ".join(board.fen().split()[:4])
                signature = "\n".join((board.uci_variant, str(board.chess960), position, moves))
                key = hashlib.sha256(signature.encode()).hexdigest()
                record = {
                    "file": str(path), "game": number, "white": game.headers["White"],
                    "black": game.headers["Black"], "result": game.headers["Result"],
                }
                groups.setdefault(key, []).append(record)
    return {"games": total, "empty": empty, "groups": [g for g in groups.values() if len(g) > 1]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path)
    args = parser.parse_args()
    try:
        result = inspect(args.files)
    except (OSError, ValueError) as error:
        parser.exit(2, f"{error}\n")
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
