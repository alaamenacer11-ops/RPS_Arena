import os
import shutil
 
import matplotlib
import numpy as np
import tensorflow as tf
import tensorflow_datasets as tfds
 
import config
 
matplotlib.use("Agg")
import matplotlib.pyplot as plt
 
CLASSES = ["nothing", "paper", "rock", "scissors"]
TFDS_NAMES = ["rock", "paper", "scissors"]
SIZE = (config.IMG_SIZE, config.IMG_SIZE)
 
 
def resize(image):
    return tf.cast(tf.image.resize(image, SIZE), tf.uint8).numpy()
 
 
def load_tfds(split):
    data = tfds.load("rock_paper_scissors", split=split, as_supervised=True)
    return [(resize(x), CLASSES.index(TFDS_NAMES[int(y)])) for x, y in data]
 
 
def load_webcam():
    train, val = [], []
    for label, name in enumerate(CLASSES):
        folder = f"data/webcam/{name}"
        files = os.listdir(folder) if os.path.isdir(folder) else []
        files = sorted((f for f in files if f.endswith(".jpg")), key=lambda f: (len(f), f))
        photos = [(resize(tf.io.decode_jpeg(tf.io.read_file(f"{folder}/{f}"), 3)), label)
                  for f in files]
        cut = int(len(photos) * 0.8)
        train += photos[:cut]
        val += photos[cut:]
    return train, val
 
 
augment = tf.keras.Sequential([
    tf.keras.layers.RandomFlip("horizontal"),
    tf.keras.layers.RandomRotation(0.1),
    tf.keras.layers.RandomZoom(0.1),
    tf.keras.layers.RandomBrightness(0.2),
])
 
 
def make_ds(data, training=False):
    images, labels = zip(*data)
    ds = tf.data.Dataset.from_tensor_slices((np.stack(images), np.array(labels)))
    if training:
        ds = ds.shuffle(len(labels))
    ds = ds.batch(32)
    if training:
        ds = ds.map(lambda x, y: (augment(x, training=True), y))
    return ds.map(lambda x, y: (tf.cast(x, tf.float32) / 255.0, y))
 
 
def build_model():
    base = tf.keras.applications.InceptionV3(
        input_shape=SIZE + (3,), include_top=False, weights="imagenet")
    trunk = tf.keras.Model(base.input, base.get_layer("mixed7").output)
    trunk.trainable = False
    inputs = tf.keras.Input(SIZE + (3,))
    x = tf.keras.layers.Flatten()(trunk(inputs, training=False))
    x = tf.keras.layers.Dense(256, activation="relu")(x)
    x = tf.keras.layers.Dropout(0.3)(x)
    outputs = tf.keras.layers.Dense(len(CLASSES), activation="softmax")(x)
    return tf.keras.Model(inputs, outputs), trunk
 
 
def fit(model, train_ds, val_ds, rate):
    model.compile(optimizer=tf.keras.optimizers.Adam(rate),
                  loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    return model.fit(train_ds, validation_data=val_ds, epochs=10).history
 
 
def save_graphs(history):
    os.makedirs("graphs", exist_ok=True)
    for metric in ["accuracy", "loss"]:
        plt.figure()
        plt.plot(history[metric], label="train")
        plt.plot(history[f"val_{metric}"], label="validation")
        plt.title(metric)
        plt.legend()
        plt.savefig(f"graphs/{metric}_vs_epochs.png")
        plt.close()
 
 
def main():
    web_train, web_val = load_webcam()
    test_ds = make_ds(load_tfds("test"))
    train_ds = make_ds(load_tfds("train") + web_train * 3, training=True)
    val_ds = make_ds(web_val) if web_val else test_ds
 
    model, trunk = build_model()
    first = fit(model, train_ds, val_ds, 1e-4)
 
    trunk.trainable = True
    for layer in trunk.layers[:-30]:
        layer.trainable = False
    second = fit(model, train_ds, val_ds, 1e-5)
 
    save_graphs({key: first[key] + second[key] for key in first})
    print("test [loss, acc]:", model.evaluate(test_ds, verbose=0))
 
    os.makedirs("models", exist_ok=True)
    backup = config.MODEL_PATH + ".bak"
    if os.path.exists(config.MODEL_PATH) and not os.path.exists(backup):
        shutil.copy2(config.MODEL_PATH, backup)
    model.save(config.MODEL_PATH)
 
 
if __name__ == "__main__":
    main()
 