import os
import cv2
import config
from camera import open_camera, read_frame, draw_box, get_hand_crop

DATA_DIR = "data/webcam"
KEYS = {ord("r"): "rock", ord("p"): "paper", ord("s"): "scissors", ord("n"): "nothing"}

def next_free_path(folder, label):
    n = 1
    while True:
        path = os.path.join(folder, f"{label}_{n}.jpg")
        if not os.path.exists(path):
            return path
        n += 1


def collect_photos():
    cap = open_camera()
    if cap is None:
        return

    for label in KEYS.values():
        os.makedirs(os.path.join(DATA_DIR, label), exist_ok=True)

        print("r = rock, p = paper, s = scissors, n = nothing, q = quit")

    while True:
        frame = read_frame(cap)
        if frame is None:
            print("Could not read camera frame.")
            break

        cv2.imshow("Photo Collection", draw_box(frame.copy(), config.BOX))
        key = cv2.waitKey(1) & 0xFF

        if key == ord("q"):
            break

        if key in KEYS:
            label = KEYS[key]
            crop = get_hand_crop(frame, config.BOX)
            if crop.size == 0:
                print("Invalid crop. Image not saved.")
                continue
            path = next_free_path(os.path.join(DATA_DIR, label), label)
            cv2.imwrite(path, crop)
            print("Saved:", path)

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    collect_photos()