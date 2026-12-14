"""P3 - overlay.py
Everything drawn on screen.

STAND-IN: plain text only. P3 replaces with the real designs.
"""
import cv2

import config

FONT = cv2.FONT_HERSHEY_SIMPLEX


def _text(frame, text, pos, color=None, scale=0.8):
    cv2.putText(frame, text, pos, FONT, scale, color or config.COLORS["text"], 2)


def draw_box(frame):
    x1, y1, x2, y2 = config.BOX
    cv2.rectangle(frame, (x1, y1), (x2, y2), config.COLORS["text"], 2)


def draw_countdown(frame, n):
    _text(frame, str(n), (300, 250), scale=3)


def draw_round_info(frame, round_no, player_score, ai_score):
    _text(frame, f"Round {round_no}   You {player_score} - {ai_score} AI", (20, 40))


def draw_moves(frame, player_move, confidence, ai_move):
    _text(frame, f"You: {player_move} {confidence:.0%}   AI: {ai_move}", (20, 80))


def draw_result(frame, result):
    """result = "win" / "lose" / "draw" """
    _text(frame, result.upper(), (20, 120), config.COLORS[result], 1.2)


def draw_game_over(frame, winner, stats):
    _text(frame, f"GAME OVER - winner: {winner}", (20, 200))
    _text(frame, str(stats.get("habit", "")), (20, 240), scale=0.6)


def draw_menu(frame, options, selected):
    for i, opt in enumerate(options):
        mark = "> " if i == selected else "  "
        _text(frame, mark + opt, (40, 80 + 40 * i))


if __name__ == "__main__":
    import numpy as np
    f = np.zeros((480, 640, 3), dtype="uint8")
    draw_menu(f, ["Play", "Leaderboard", "Quit"], 0)
    cv2.imwrite("graphs/overlay_test.png", f)
    print("saved graphs/overlay_test.png")
