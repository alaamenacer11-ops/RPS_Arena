import os
import shutil

import tensorflow as tf

import config

CLASSES = ["nothing", "paper", "rock", "scissors"]   # same order as the model output
DATA_DIR = "data/webcam"
BACKUP_PATH = "models/rps_model_original.h5"
EPOCHS = 5

# Adapted from: https://www.tensorflow.org/tutorials/images/data_augmentation
augment = tf.keras.Sequential([
    tf.keras.layers.RandomRotation(0.05),
    tf.keras.layers.RandomZoom(0.1),
    tf.keras.layers.RandomBrightness(0.2),
])


# Adapted from: https://www.tensorflow.org/api_docs/python/tf/keras/utils/image_dataset_from_directory
def load_photos():
    """Load data/webcam/<class>/ photos, 80% for training and 20% for checking."""
    return tf.keras.utils.image_dataset_from_directory(
        DATA_DIR, class_names=CLASSES,
        image_size=(config.IMG_SIZE, config.IMG_SIZE),
        batch_size=32, label_mode="int",
        validation_split=0.2, subset="both", seed=42)


def prepare(dataset, train=False):
    """Augment (training only) and scale pixels to 0-1, like camera.preprocess."""
    if train:
        dataset = dataset.map(lambda x, y: (augment(x, training=True), y))
    return dataset.map(lambda x, y: (x / 255.0, y)).prefetch(tf.data.AUTOTUNE)


# See: https://www.tensorflow.org/tutorials/keras/save_and_load
def fine_tune():
    if not os.path.exists(BACKUP_PATH):
        shutil.copy(config.MODEL_PATH, BACKUP_PATH)   # keep the original safe
        print("Backup saved to", BACKUP_PATH)

    train_ds, val_ds = load_photos()
    model = tf.keras.models.load_model(config.MODEL_PATH, compile=False)
    model.compile(optimizer=tf.keras.optimizers.Adam(1e-5),   # very small steps
                  loss="sparse_categorical_crossentropy", metrics=["accuracy"])

    print("Check photos before:", model.evaluate(prepare(val_ds), verbose=0))
    model.fit(prepare(train_ds, train=True),
              validation_data=prepare(val_ds), epochs=EPOCHS)
    print("Check photos after:", model.evaluate(prepare(val_ds), verbose=0))

    model.save(config.MODEL_PATH)
    print("Saved to", config.MODEL_PATH)


if __name__ == "__main__":
    fine_tune()