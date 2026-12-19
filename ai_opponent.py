# ai_opponent.py - P5: Adaptive AI for RPS Arena
# References:
#   random module: https://docs.python.org/3/library/random.html
#   dictionaries:  https://docs.python.org/3/tutorial/datastructures.html


import random
from config import MOVES, COUNTER, RANDOM_ROUNDS, RANDOM_CHANCE
import os
import json

def count_moves(history):
    """Count how many times each move was played."""
    counts = {"rock": 0, "paper": 0, "scissors": 0}
    for move in history:
        counts[move] += 1
    return counts


def build_transitions(history):
    """Count what the player played AFTER each move."""
    next_count= {
        "rock":   {'rock': 0,  'paper': 0, 'scissors': 0},
        "paper":   {"rock": 0, "paper": 0, "scissors": 0},
        "scissors": {'rock': 0, "paper": 0, 'scissors': 0},
    }
    for i in range(len(history) - 1):
        next_count[history[i]][history[i + 1]] += 1
    return next_count


def predict_next(history):
    """Guess the player's next move (None if not enough data)."""
    
    if len(history) < 2:
        return None
    after_last = build_transitions(history)[history[-1]]
    
    if sum(after_last.values()) == 0:
        return None
    return max(after_last, key=after_last.get)


def ai_choose(history, difficulty='hard'):
    """Easy = random. Hard = beat the player's habit."""
    
    if difficulty =='easy':
        return random.choice(MOVES)
    
    if len(history) < RANDOM_ROUNDS:  # not enough data yet
        return random.choice(MOVES)
    
    if random.random() < RANDOM_CHANCE:     # 20% surprise
        return random.choice(MOVES)
    guess = predict_next(history)
    
    if guess is None:
        return random.choice(MOVES)
    return COUNTER[guess]    # play what beats the guess


def get_stats(history):
    """Percentage of each move + a sentence about the favourite move."""
    
    counts = count_moves(history)
    stats = {}
    if len(history) == 0:
        return {"habit": 'No moves played'}
    for move in counts:
        stats[move] = round(counts[move] / len(history) * 100)
    fav = max(counts, key=counts.get)
    stats["habit"] = f"You played {fav} {stats[fav]}% of the time"
    return stats

HISTORY_PATH = "data/history.json"


# Reference: https://docs.python.org/3/library/json.html
def read_all_histories():
    """Return every player's saved moves ({} if no usable file)."""
    try:
        with open(HISTORY_PATH, "r", encoding="utf-8") as file:
            return json.load(file)
    except (OSError, json.JSONDecodeError):
        return {}


def load_history(name):
    """Return one player's past moves."""
    return read_all_histories().get(name.lower(), [])


def save_history(name, new_moves):
    """Add this game's moves, keeping the last 200."""
    data = read_all_histories()
    key = name.lower()
    data[key] = (data.get(key, []) + new_moves)[-200:]
    os.makedirs(os.path.dirname(HISTORY_PATH), exist_ok=True)
    with open(HISTORY_PATH, "w", encoding="utf-8") as file:
        json.dump(data, file)
# Test
if __name__ == "__main__":
    history = []
    ai_score = 0
    for r in range(20):
        ai = ai_choose(history)
        if ai == "paper":        # the player always plays rock
            ai_score += 1
        history.append("rock")
    print("AI won", ai_score, 'out of 20')
    print(get_stats(['rock', "rock", 'paper', "rock", 'scissors']))

    
