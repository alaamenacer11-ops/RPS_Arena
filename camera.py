import cv2
import numpy as np
from collections import Counter, deque

import config

_recent = deque(maxlen=config.SMOOTH_FRAMES)

#Refrences:OpenCV VideoCapture documentation
#https://docs.opencv.org/4.x/dd/d43/tutorial_py_video_display.html

#modifications:Added a camera availibilty check
#if the camera can not open,the function releases it and return None to allow keyboard mode
def open_camera():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Camera not found. Switching to keyboard mode.")
        cap.release()
        return None
    return cap
#Refrences:OpenCV VideoCapture documentation
#https://docs.opencv.org/4.x/dd/d43/tutorial_py_video_display.html

#modifications:Added horizontal flipping to create a mirrored camera view and return None if frame capture fails

def read_frame(cap):
    ok, frame = cap.read()
    if not ok:
        return None
    return cv2.flip(frame, 1)

#Refrences:OpenCV drawing functions
#https://docs.opencv.org/4.x/dc/da5/tutorial_py_drawing_functions.html
#modifications:Uses the configurable BOX coordinates from config.py when no custom box is provided
def draw_box(frame, box=None):
    x1, y1, x2, y2 = box or config.BOX
    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
    return frame
#Refrence:NumPy array indexing and slicing
#https://numpy.org/doc/stable/user/basics.indexing.html
#modifications:Uses configurable bounding box coordinates and return a copy of the selected image region

def get_hand_crop(frame, box=None):
    x1, y1, x2, y2 = box or config.BOX
    return frame[y1:y2, x1:x2].copy()

#Refrences:OpenCV color conversion and iamge resizing:
#https://docs.openCV.org/4.x/d6/d00/tutorial_py_root.html
#implementations:converting the image from BGR to RGB,resize it ,nomalizes pixel values between 0 and 1,adds a batch of dimension for model input

def preprocess(crop):
    rgb = cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)
    rgb = cv2.resize(rgb, (config.IMG_SIZE, config.IMG_SIZE))
    rgb = rgb.astype("float32") / 255.0
    return np.expand_dims(rgb, axis=0)

#Refrences:Python Collections documentation
#https://docs.python.org/3/library/collections.html
#implementations:Uses counter to find the most frequent prediction in the recent history and reduce unstable predections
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