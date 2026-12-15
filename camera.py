import cv2
import numpy as np
from collections import Counter, deque

import config

_recent = deque(maxlen=config.SMOOTH_FRAMES)


def open_camera():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Camera not found. Switching to keyboard mode.")
        cap.release()
        return None
    return cap


def read_frame(cap):
    ok, frame = cap.read()
    if not ok:
        return None
    return cv2.flip(frame, 1)


def draw_box(frame, box=None):
    x1, y1, x2, y2 = box or config.BOX
    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
    return frame


def get_hand_crop(frame, box=None):
    x1, y1, x2, y2 = box or config.BOX
    return frame[y1:y2, x1:x2].copy()


def preprocess(crop):
    rgb = cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)
    rgb = cv2.resize(rgb, (config.IMG_SIZE, config.IMG_SIZE))
    rgb = rgb.astype("float32") / 255.0
    return np.expand_dims(rgb, axis=0)


def smooth(move):
    _recent.append(move)
    return Counter(_recent).most_common(1)[0][0]


if __name__ == "__main__":
    cap = open_camera()
    if cap is None:
        raise SystemExit
    while True:
        frame = read_frame(cap)
        if frame is None:
            break
        crop = get_hand_crop(frame)
        cv2.imshow("camera test (q to quit)", draw_box(frame.copy()))
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
    print("Model input shape:", preprocess(crop).shape)
    cap.release()
    cv2.destroyAllWindows()