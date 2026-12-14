"""P6 - main.py
Menu loop + main game loop joining every module.

STAND-IN: a keyboard-only text game so the team has something running from day 1.
P6 replaces it with the real webcam loop (see "The main game loop" in the plan).
"""
import ai_opponent
import leaderboard
from game import Game

KEYS = {"r": "rock", "p": "paper", "s": "scissors"}


def play_text_game():
    name = input("Your name: ").strip() or "Player"
    diff = input("Difficulty (easy/hard): ").strip().lower() or "easy"
    game = Game(name, difficulty=diff)
    while not game.is_over():
        key = input(f"Round {game.round_no} - r/p/s: ").strip().lower()
        if key not in KEYS:
            continue
        player = KEYS[key]
        ai = ai_opponent.ai_choose(game.history, diff)
        result = game.play_round(player, ai)
        game.history.append(player)
        print(f"  You {player} vs AI {ai} -> {result}  ({game.player_score}-{game.ai_score})")
    print("Winner:", game.get_winner(), ai_opponent.get_stats(game.history))
    leaderboard.save_score(name, game.player_score)


if __name__ == "__main__":
    while True:
        choice = input("\n1 Play  2 Leaderboard  3 Quit: ").strip()
        if choice == "1":
            play_text_game()
        elif choice == "2":
            for n, s in leaderboard.top_scores():
                print(f"  {n}: {s}")
        elif choice == "3":
            break
