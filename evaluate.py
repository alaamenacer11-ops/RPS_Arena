import os                                    

import matplotlib                            
matplotlib.use("Agg")                        
import matplotlib.pyplot as plt              
import numpy as np
import tensorflow as tf
import tensorflow_datasets as tfds
from sklearn.metrics import ConfusionMatrixDisplay, confusion_matrix   

from config import IMG_SIZE, MODEL_PATH, MOVES

GRAPHS_DIR = "graphs"                       


# See: https://www.tensorflow.org/tutorials/keras/save_and_load
def load_trained_model():
    """Load the trained model file made by P1."""
    model = tf.keras.models.load_model(MODEL_PATH)
    print("Model loaded from", MODEL_PATH)
    return model


# Adapted from: https://www.tensorflow.org/datasets/overview
# Dataset info: https://www.tensorflow.org/datasets/catalog/rock_paper_scissors
def load_dataset_test():
    dataset, info = tfds.load("rock_paper_scissors", split="test", as_supervised=True, with_info=True)

    label_names = info.features["label"].names
    print("Dataset label order:", label_names)
    if label_names != MOVES:
        raise ValueError(f"Label order {label_names} is different from config.MOVES {MOVES}")

    images = []
    labels = []
    for image, label in tfds.as_numpy(dataset):
        image = tf.image.resize(image, (IMG_SIZE, IMG_SIZE)).numpy()
        image = image / 255.0
        images.append(image)
        labels.append(label)

    return np.array(images), np.array(labels)


# See: https://www.tensorflow.org/api_docs/python/tf/keras/Model#predict
# and https://numpy.org/doc/stable/reference/generated/numpy.argmax.html
def predict_labels(model, images):
    """Ask the model to guess every photo -> array of label numbers (0/1/2)."""
    probabilities = model.predict(images, batch_size=32, verbose=0)
    return np.argmax(probabilities, axis=1)


# See: https://docs.python.org/3/library/functions.html#zip
def calculate_accuracy(correct_labels, predicted_labels):
    """Count how many guesses are right -> accuracy between 0 and 1."""
    right = 0
    for correct, guess in zip(correct_labels, predicted_labels):
        if correct == guess:
            right += 1
    return right / len(correct_labels)

# Adapted from: https://scikit-learn.org/stable/modules/generated/sklearn.metrics.ConfusionMatrixDisplay.html
def save_confusion_matrix(correct_labels, predicted_labels, title, filename):
    """Make a confusion matrix, save it as an image in graphs/, and return the matrix."""
    matrix = confusion_matrix(correct_labels, predicted_labels, labels=[0, 1, 2])

    display = ConfusionMatrixDisplay(matrix, display_labels=MOVES)
    display.plot(cmap="Blues", values_format="d")
    plt.title(title)

    os.makedirs(GRAPHS_DIR, exist_ok=True)
    path = os.path.join(GRAPHS_DIR, filename)
    plt.savefig(path, bbox_inches="tight")
    plt.close()
    print("Confusion matrix saved to", path)

    return matrix

# Sorting adapted from: https://www.geeksforgeeks.org/?p=1146153
def most_confused(matrix, top=3):
    """Find the most common mistakes, e.g. 'scissors read as paper: 25 times'."""
    mistakes = []
    for true_index in range(len(MOVES)):
        for guess_index in range(len(MOVES)):
            count = matrix[true_index][guess_index]
            if true_index != guess_index and count > 0:
                mistakes.append({
                    "true": MOVES[true_index],
                    "guess": MOVES[guess_index],
                    "count": int(count),
                })

    ranked = sorted(mistakes, key=lambda mistake: mistake["count"], reverse=True)
    return [f"{m['true']} read as {m['guess']}: {m['count']} times" for m in ranked[:top]]

if __name__ == "__main__":
    model = load_trained_model()

    test_images, test_labels = load_dataset_test()
    print("Number of test photos:", len(test_images))

    predicted_labels = predict_labels(model, test_images)

    accuracy = calculate_accuracy(test_labels, predicted_labels)
    print("Accuracy:", round(accuracy * 100, 2), "%")

    matrix = save_confusion_matrix(test_labels, predicted_labels,
                                   "Dataset test set", "confusion_matrix_dataset.png")

    print(matrix)

    print("Most common mistakes:")
    for line in most_confused(matrix):
        print(" -", line)
