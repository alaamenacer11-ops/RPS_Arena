"""P5 - ai_opponent.py
The AI opponent, end-of-game stats and the AI brain panel.

STAND-IN: random AI only. P5 replaces with the adaptive AI.
"""
import random
from collections import Counter

import config


def ai_choose(history, difficulty):
    """-> "rock" / "paper" / "scissors" """
    return random.choice(config.MOVES)


def get_stats(history):
    """-> {"rock": 60, "paper": 20, "scissors": 20, "habit": "..."} (percentages)"""
    counts = Counter(history)
    total = max(len(history), 1)
    stats = {m: round(100 * counts[m] / total) for m in config.MOVES}
    stats["habit"] = ""
    return stats


def predict_next(history):
    """-> ("rock", 0.70)  the AI's guess of the player's next move"""
    return random.choice(config.MOVES), 0.33


def draw_ai_brain(frame, guess, conf, ai_move):
    """Draws the AI brain panel on screen (Hard mode only)."""
    pass


if __name__ == "__main__":
    print(ai_choose(["rock"] * 5, "hard"), get_stats(["rock", "rock", "paper"]))
