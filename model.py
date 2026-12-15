# Adapted from: https://github.com/Data-Science-Community-SRM/Hand-Gesture-Recognition-Rock-Paper-Scissor
# Pretrained InceptionV3 transfer-learning model (Model_4_classes.h5), MIT License.
import numpy as np
import tensorflow as tf

import config

MODEL_FILE = "models/Model_4_classes.h5"

# Index order of the repo's 4-class output. Check the class_indices printed in
# their TrainInception_4classes.ipynb and replace this list if it differs.
SOURCE_CLASSES = ["nothing", "paper", "rock", "scissors"]

_model = tf.keras.models.load_model(MODEL_FILE, compile=False)


def predict_move(image):
    """image: float32 array of shape (1, IMG_SIZE, IMG_SIZE, 3), values 0-1.
    Returns (move_name, confidence) over rock/paper/scissors only, e.g. ("rock", 0.93)."""
    probs = _model.predict(image, verbose=0)[0]
    scores = {name: float(probs[i]) for i, name in enumerate(SOURCE_CLASSES)
              if name in config.MOVES}
    best = max(scores, key=scores.get)
    total = sum(scores.values())
    return best, scores[best] / total


if __name__ == "__main__":
    dummy = np.random.rand(1, config.IMG_SIZE, config.IMG_SIZE, 3).astype("float32")
    print(predict_move(dummy))