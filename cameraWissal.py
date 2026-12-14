
import cv2
import numpy as np
from collections import Counter, deque

predictions = deque(maxlen=5)

# The box will be provided by the shared team config during integration
def draw_box(frame, BOX=None):
    if BOX is None:
        import config
        BOX = config.BOX

    x1, y1, x2, y2 = BOX
    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
    return frame

def get_hand_crop(frame, BOX=None):
    if BOX is None:
        import config
        BOX = config.BOX

    x1, y1, x2, y2 = BOX
    return frame[y1:y2, x1:x2].copy()

def preprocess(crop):
    crop = cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)
    crop = cv2.resize(crop, (150, 150))
    crop = crop.astype("float32") / 255.0
    crop = np.expand_dims(crop, axis=0)
    return crop

def smooth(move):
    predictions.append(move)
    return Counter(predictions).most_common(1)[0][0]

def open_camera():
    """Open webcam safely."""
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Camera not found. Switching to keyboard mode.")
        cap.release()
        return None

    return cap


def get_frame(cap):
    """Read and mirror webcam frame."""
    ret, frame = cap.read()

    if not ret:
        return None

    frame = cv2.flip(frame, 1)
    return frame
