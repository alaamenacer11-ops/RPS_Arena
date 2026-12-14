"""P4 - leaderboard.py
Save name + score to JSON, show the top 5.

STAND-IN: minimal working version. P4 checks/finishes it.
"""
import json
import os

import config


def _load():
    if not os.path.exists(config.LEADERBOARD_PATH):
        return []
    with open(config.LEADERBOARD_PATH) as f:
        return json.load(f)


def save_score(name, score):
    scores = _load()
    scores.append([name, score])
    os.makedirs(os.path.dirname(config.LEADERBOARD_PATH), exist_ok=True)
    with open(config.LEADERBOARD_PATH, "w") as f:
        json.dump(scores, f, indent=2)


def top_scores(n=5):
    """-> [("Sara", 5), ("Ali", 4), ...]"""
    scores = sorted(_load(), key=lambda s: s[1], reverse=True)
    return [tuple(s) for s in scores[:n]]


if __name__ == "__main__":
    print(top_scores())
