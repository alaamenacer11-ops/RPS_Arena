"""P4 - game.py
Game rules and score keeping.

STAND-IN: minimal working version. P4 finishes it (keyboard fallback, difficulty...).
"""
import config

BEATS = {"rock": "scissors", "paper": "rock", "scissors": "paper"}


def decide_winner(player, ai):
    """-> "win" / "lose" / "draw" (from the player's side)"""
    if player == ai:
        return "draw"
    return "win" if BEATS[player] == ai else "lose"


class Game:
    def __init__(self, name, best_of=config.BEST_OF, difficulty="easy"):
        self.name = name
        self.best_of = best_of
        self.difficulty = difficulty
        self.player_score = 0
        self.ai_score = 0
        self.round_no = 1
        self.history = []

    def play_round(self, player_move, ai_move):
        """-> "win"/"lose"/"draw", updates score"""
        result = decide_winner(player_move, ai_move)
        if result == "win":
            self.player_score += 1
        elif result == "lose":
            self.ai_score += 1
        self.round_no += 1
        return result

    def is_over(self):
        need = self.best_of // 2 + 1
        return self.player_score >= need or self.ai_score >= need

    def get_winner(self):
        """-> "player" / "ai" / "draw" """
        if self.player_score > self.ai_score:
            return "player"
        if self.ai_score > self.player_score:
            return "ai"
        return "draw"


if __name__ == "__main__":
    assert decide_winner("rock", "scissors") == "win"
    assert decide_winner("rock", "paper") == "lose"
    assert decide_winner("rock", "rock") == "draw"
    print("game.py ok")
