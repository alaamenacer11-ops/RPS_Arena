import os

import matplotlib.pyplot as plt
import tensorflow as tf

import config

DATA_ROOT = "/content/cls"
WEBCAM_DIR = "data/webcam"
GRAPH_DIR = "graphs"
AUTOTUNE = tf.data.AUTOTUNE

augment = tf.keras.Sequential([
    tf.keras.layers.RandomFlip("horizontal"),
    tf.keras.layers.RandomRotation(0.1),
    tf.keras.layers.RandomZoom(0.1),
    tf.keras.layers.RandomBrightness(0.2),
])


def load(path, shuffle=False):
    return tf.keras.utils.image_dataset_from_directory(
        path, class_names=config.MOVES,
        image_size=(config.IMG_SIZE, config.IMG_SIZE),
        batch_size=32, label_mode="int", shuffle=shuffle, seed=42)


def prep(ds, train=False):
    if train:
        ds = ds.map(lambda x, y: (augment(x, training=True), y))
    return ds.map(lambda x, y: (x / 255.0, y)).prefetch(AUTOTUNE)


def build_model():
    base = tf.keras.applications.InceptionV3(
        input_shape=(config.IMG_SIZE, config.IMG_SIZE, 3),
        include_top=False, weights="imagenet")
    trunk = tf.keras.Model(base.input, base.get_layer("mixed7").output)
    trunk.trainable = False

    inputs = tf.keras.Input((config.IMG_SIZE, config.IMG_SIZE, 3))
    x = trunk(inputs, training=False)
    x = tf.keras.layers.Flatten()(x)
    x = tf.keras.layers.Dense(256, activation="relu")(x)
    outputs = tf.keras.layers.Dense(len(config.MOVES), activation="softmax")(x)
    return tf.keras.Model(inputs, outputs), trunk


def train(model, train_ds, val_ds, epochs, optimizer):
    model.compile(optimizer=optimizer,
                  loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    return model.fit(train_ds, validation_data=val_ds, epochs=epochs)


def save_graphs(h1, h2):
    os.makedirs(GRAPH_DIR, exist_ok=True)
    split = len(h1.history["accuracy"])
    for metric in ["accuracy", "loss"]:
        plt.figure()
        for key, label in [(metric, "train"), (f"val_{metric}", "validation")]:
            plt.plot(h1.history[key] + h2.history[key], label=label)
        plt.axvline(split, color="grey", linestyle="--", label="unfreeze top layers")
        plt.title(metric)
        plt.xlabel("epoch")
        plt.legend()
        plt.savefig(os.path.join(GRAPH_DIR, f"{metric}.png"))
        plt.close()


def fine_tune_webcam(model):
    web_train, web_val = tf.keras.utils.image_dataset_from_directory(
        WEBCAM_DIR, class_names=config.MOVES,
        image_size=(config.IMG_SIZE, config.IMG_SIZE),
        batch_size=32, label_mode="int", validation_split=0.2,
        subset="both", seed=42)

    print("webcam validation before:", model.evaluate(prep(web_val), verbose=0))
    model.compile(optimizer=tf.keras.optimizers.Adam(1e-5),
                  loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    model.fit(prep(web_train, train=True), validation_data=prep(web_val), epochs=5)
    print("webcam validation after:", model.evaluate(prep(web_val), verbose=0))


if __name__ == "__main__":
    train_ds = prep(load(f"{DATA_ROOT}/train", shuffle=True), train=True)
    val_ds = prep(load(f"{DATA_ROOT}/valid"))
    test_ds = prep(load(f"{DATA_ROOT}/test"))

    model, trunk = build_model()
    h1 = train(model, train_ds, val_ds, 10, tf.keras.optimizers.RMSprop(1e-3))

    trunk.trainable = True
    for layer in trunk.layers[:-30]:
        layer.trainable = False
    h2 = train(model, train_ds, val_ds, 10, tf.keras.optimizers.Adam(1e-5))

    save_graphs(h1, h2)
    model.save(config.MODEL_PATH)
    print("dataset test:", model.evaluate(test_ds, verbose=0))

    fine_tune_webcam(model)
    model.save(config.MODEL_PATH)