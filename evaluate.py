import os

import cv2
import matplotlib
matplotlib.use("Agg")                        # save images without opening a window
import matplotlib.pyplot as plt
import numpy as np
import tensorflow as tf
from sklearn.metrics import ConfusionMatrixDisplay, confusion_matrix

from camera import preprocess
from config import MODEL_PATH

CLASSES = ["nothing", "paper", "rock", "scissors"]   # must match the model's output order (see model.py)
TEST_DIR = "data/webcam_test"
GRAPHS_DIR = "graphs"
RESULT_NAME = "confusion_matrix_webcam_after.png"          # change to ..._after.png after fine-tuning


# Loading a model: https://www.tensorflow.org/tutorials/keras/save_and_load
def load_trained_model():
    model = tf.keras.models.load_model(MODEL_PATH, compile=False)
    print("Model loaded from", MODEL_PATH)
    return model


# Reading photos: https://docs.opencv.org/4.x/db/deb/tutorial_display_image.html
def load_webcam_test():
    """Load every photo in data/webcam_test/<class>/ with its correct label number."""
    images = []
    labels = []
    for index, name in enumerate(CLASSES):
        folder = os.path.join(TEST_DIR, name)
        if not os.path.isdir(folder):
            print("Folder missing, skipped:", folder)
            continue
        for file in sorted(os.listdir(folder)):
            photo = cv2.imread(os.path.join(folder, file))
            if photo is None:                # not an image
                continue
            images.append(preprocess(photo)[0])   # same preparation as the game
            labels.append(index)
    return np.array(images), np.array(labels)


# Predicting: https://www.tensorflow.org/api_docs/python/tf/keras/Model#predict
# argmax: https://numpy.org/doc/stable/reference/generated/numpy.argmax.html
def predict_labels(model, images):
    probabilities = model.predict(images, batch_size=32, verbose=0)
    return np.argmax(probabilities, axis=1)


# zip: https://docs.python.org/3/library/functions.html#zip
def calculate_accuracy(correct_labels, predicted_labels):
    right = 0
    for correct, guess in zip(correct_labels, predicted_labels):
        if correct == guess:
            right += 1
    return right / len(correct_labels)


def per_class_accuracy(matrix):
    """Accuracy for each gesture: correct answers in a row / photos in that row."""
    result = {}
    for index, name in enumerate(CLASSES):
        total = int(matrix[index].sum())
        if total > 0:
            result[name] = round(float(matrix[index][index] / total * 100), 1)
    return result


# Adapted from: https://scikit-learn.org/stable/modules/generated/sklearn.metrics.ConfusionMatrixDisplay.html
def save_confusion_matrix(correct_labels, predicted_labels, title, filename):
    matrix = confusion_matrix(correct_labels, predicted_labels,
                              labels=list(range(len(CLASSES))))

    display = ConfusionMatrixDisplay(matrix, display_labels=CLASSES)
    display.plot(cmap="Blues", values_format="d")
    plt.title(title)

    os.makedirs(GRAPHS_DIR, exist_ok=True)
    path = os.path.join(GRAPHS_DIR, filename)
    plt.savefig(path, bbox_inches="tight")
    plt.close()
    print("Confusion matrix saved to", path)

    return matrix


# Sorting a list of dicts: https://www.geeksforgeeks.org/?p=1146153
def most_confused(matrix, top=3):
    mistakes = []
    for true_index in range(len(CLASSES)):
        for guess_index in range(len(CLASSES)):
            count = matrix[true_index][guess_index]
            if true_index != guess_index and count > 0:
                mistakes.append({
                    "true": CLASSES[true_index],
                    "guess": CLASSES[guess_index],
                    "count": int(count),
                })

    ranked = sorted(mistakes, key=lambda mistake: mistake["count"], reverse=True)
    return [f"{m['true']} read as {m['guess']}: {m['count']} times" for m in ranked[:top]]


if __name__ == "__main__":
    model = load_trained_model()

    test_images, test_labels = load_webcam_test()
    print("Number of test photos:", len(test_images))
    if len(test_images) == 0:
        print("No photos found in", TEST_DIR)
        raise SystemExit

    predicted_labels = predict_labels(model, test_images)

    accuracy = calculate_accuracy(test_labels, predicted_labels)
    print("Accuracy:", round(accuracy * 100, 2), "%")

    matrix = save_confusion_matrix(test_labels, predicted_labels,
                                   "Webcam test photos", RESULT_NAME)
    print(matrix)

    print("Accuracy per gesture (%):", per_class_accuracy(matrix))

    print("Most common mistakes:")
    for line in most_confused(matrix):
        print(" -", line)
