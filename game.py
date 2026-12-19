from config import BEST_OF, MOVES

BEATS = {"rock": "scissors", "scissors": "paper", "paper": "rock"}
KEY_TO_MOVE = {"r": "rock", "p": "paper", "s": "scissors"}

# Raising errors: https://docs.python.org/3/tutorial/errors.html#raising-exceptions
def decide_winner(player, ai):
    if player not in MOVES or ai not in MOVES:
        raise ValueError(f"Invalid move: {player}, {ai}")
    elif player == ai:
        return "draw"
    elif BEATS[player] == ai:
        return "win"
    else:
        return "lose"

class Game:
    def __init__(self, name, best_of=BEST_OF, difficulty="easy"):
        """Start a new game for one player."""
        self.name = name
        self.best_of = best_of
        self.difficulty = difficulty
        self.wins_needed = best_of // 2 + 1
        self.player_score = 0
        self.ai_score = 0
        self.round_no = 0
        self.history = []
        self.results = []
        self.past = []

    # Raising errors: https://docs.python.org/3/tutorial/errors.html#raising-exceptions
    def play_round(self, player_move, ai_move):
        if self.is_over():
            raise RuntimeError("Game is finished, please start a new game.")
        result = decide_winner(player_move, ai_move)
        self.round_no += 1
        self.history.append(player_move)
        self.results.append(result)
        if result == "win":
            self.player_score += 1
        elif result == "lose":
            self.ai_score += 1
        return result

    def is_over(self):
        return max(self.player_score, self.ai_score) >= self.wins_needed

    def get_winner(self):
        if self.player_score > self.ai_score:
            return "player"
        if self.ai_score > self.player_score:
            return "ai"
        return "draw"
