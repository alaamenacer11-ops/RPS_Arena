import json
import os
from config import LEADERBOARD_PATH

# Checking a file exists: https://www.datacamp.com/tutorial/how-to-check-if-a-file-exists-in-python
# Handling errors: https://docs.python.org/3/tutorial/errors.html#handling-exceptions
def load_scores():
    if not os.path.exists(LEADERBOARD_PATH):
        return []
    try:
        with open(LEADERBOARD_PATH, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        print("Leaderboard file is broken, starting from empty.")
        return []

POINTS = {"easy": 1, "hard": 2}


# Adapted from: https://blog.finxter.com/how-to-append-data-to-a-json-file-in-python/
def save_result(name, won, difficulty):
    """Store one finished game: who played, if they won, on which level."""
    scores = load_scores()
    scores.append({"name": name, "won": won, "difficulty": difficulty})
    os.makedirs(os.path.dirname(LEADERBOARD_PATH), exist_ok=True)
    with open(LEADERBOARD_PATH, "w", encoding="utf-8") as file:
        json.dump(scores, file, indent=2)


# setdefault: https://docs.python.org/3/library/stdtypes.html#dict.setdefault
# Sorting: https://docs.python.org/3/howto/sorting.html
def top_players(n=5):
    """Add up each player's games and return [(name, text)] best first."""
    totals = {}
    for entry in load_scores():
        if "won" not in entry:          # skip old-format entries
            continue
        player = totals.setdefault(entry["name"],
                                   {"points": 0, "wins": 0, "played": 0})
        player["played"] += 1
        if entry["won"]:
            player["wins"] += 1
            player["points"] += POINTS.get(entry["difficulty"], 1)

    ranked = sorted(totals.items(), key=lambda item: item[1]["points"],
                    reverse=True)
    return [(name, f"{d['points']} pts ({d['wins']}/{d['played']})")
            for name, d in ranked[:n]]


# testing alone (uses its own file, so the real leaderboard stays clean)
if __name__ == "__main__":
    LEADERBOARD_PATH = "data/test_leaderboard.json"
    save_result("Sara", True, "hard")
    save_result("Sara", False, "easy")
    save_result("Ali", True, "easy")
    print(top_players())
    #os.remove(LEADERBOARD_PATH)
