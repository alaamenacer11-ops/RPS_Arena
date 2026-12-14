"""P1 - model.py
Loads the trained CNN once and predicts a move from a preprocessed image.

STAND-IN: until P1 replaces this file, predict_move() returns a random move so
the rest of the team can test their parts. P1: delete the stand-in code.
"""
import random

import config


def predict_move(image):
    """image = output of camera.preprocess() -> ("rock", 0.93)"""
    # STAND-IN - replace with: probs = MODEL.predict(image, verbose=0)[0]
    return random.choice(config.MOVES), 0.50


if __name__ == "__main__":
    print(predict_move(None))
