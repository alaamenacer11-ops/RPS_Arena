"""P2 - camera.py
Webcam, hand box crop, preprocessing and smoothing.

STAND-IN: basic versions so others can test. P2 improves/finishes them.
"""
from collections import Counter, deque

import cv2
import numpy as np

import config

_recent = deque(maxlen=config.SMOOTH_FRAMES)


def open_camera():
    """-> cap, or None if no camera (no crash!)"""
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Camera not found - switching to keyboard mode.")
        return None
    return cap


def read_frame(cap):
    """-> mirrored frame, or None"""
    if cap is None:
        return None
    ok, frame = cap.read()
    return cv2.flip(frame, 1) if ok else None


def get_hand_crop(frame):
    """-> the image inside BOX"""
    x1, y1, x2, y2 = config.BOX
    return frame[y1:y2, x1:x2]


def preprocess(crop):
    """-> array shape (1, 150, 150, 3), values 0-1 (BGR converted to RGB)"""
    rgb = cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)
    rgb = cv2.resize(rgb, (config.IMG_SIZE, config.IMG_SIZE))
    return np.expand_dims(rgb.astype("float32") / 255.0, axis=0)


def smooth(move):
    """-> most common move of the last SMOOTH_FRAMES frames"""
    _recent.append(move)
    return Counter(_recent).most_common(1)[0][0]


if __name__ == "__main__":
    cap = open_camera()
    while cap is not None:
        frame = read_frame(cap)
        if frame is None:
            break
        x1, y1, x2, y2 = config.BOX
        cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 255, 255), 2)
        cv2.imshow("camera test - q to quit", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
    if cap is not None:
        cap.release()
    cv2.destroyAllWindows()
