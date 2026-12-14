# config.py  - shared by everyone. Change only after telling the group!
MOVES = ["rock", "paper", "scissors"]     # SAME ORDER as the dataset labels
IMG_SIZE = 150                            # model input: 150x150x3
MODEL_PATH = "models/rps_model.h5"
BOX = (350, 100, 600, 350)                # hand box: x1, y1, x2, y2
SMOOTH_FRAMES = 5
COUNTDOWN_SECONDS = 3
BEST_OF = 5
LEADERBOARD_PATH = "data/leaderboard.json"
COLORS = {"win": (0, 255, 0), "lose": (0, 0, 255),
          "draw": (0, 255, 255), "text": (255, 255, 255)}   # OpenCV uses BGR
