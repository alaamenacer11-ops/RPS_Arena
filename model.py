import numpy as np
import tensorflow as tf
 
import config
 
MODEL_FILE = "models/rps_model.h5"
_model = tf.keras.models.load_model(MODEL_FILE, compile=False)
 
SOURCE_CLASSES = (["Nothing", "Paper", "Rock", "Scissors"]
                  if _model.output_shape[-1] == 4 else config.MOVES)
 
 
MIN_CONFIDENCE = 0.6
 
 
def predict_move(image):
    """Return (move, confidence); move is "nothing" if unsure."""
    probs = _model.predict(image, verbose=0)[0]
    best = int(np.argmax(probs))
    label = SOURCE_CLASSES[best].lower()
    confidence = float(probs[best])
    if confidence < MIN_CONFIDENCE:
        label = "nothing"
    return label, confidence
 
 
if __name__ == "__main__":
    dummy = np.random.rand(1, config.IMG_SIZE, config.IMG_SIZE, 3).astype("float32")
    print(predict_move(dummy))