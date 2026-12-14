
import json
import os

from config import LEADERBOARD_PATH


# Adapted from: https://www.datacamp.com/tutorial/how-to-check-if-a-file-exists-in-python
# and https://docs.python.org/3/tutorial/errors.html#handling-exceptions
def load_scores():
    if not os.path.exists(LEADERBOARD_PATH):
        return []
    try:
        with open(LEADERBOARD_PATH, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        print("Leaderboard file is broken, starting from empty.")
        return []


# Adapted from: https://blog.finxter.com/how-to-append-data-to-a-json-file-in-python/
def save_score(name, score):
    scores = load_scores()
    scores.append({"name": name, "score": score})
    os.makedirs(os.path.dirname(LEADERBOARD_PATH), exist_ok=True)
    with open(LEADERBOARD_PATH, "w", encoding="utf-8") as file:
        json.dump(scores, file, indent=2)


# Adapted from: https://www.geeksforgeeks.org/?p=1146153
# and https://www.101computing.net/?p=4033
def top_scores(n=5):
    scores = load_scores()
    ranked = sorted(scores, key=lambda entry: entry["score"], reverse=True)
    return [(entry["name"], entry["score"]) for entry in ranked[:n]]


# testing alone
# if __name__ == "__main__":
#     save_score("Sara", 5)
#     save_score("Ali", 4)
#     save_score("Budi", 2)
#     save_score("Citra", 3)
#     save_score("Dewi", 1)
#     save_score("Eka", 4)
#     print("Top 5:", top_scores())
#     print("Top 3:", top_scores(3))
