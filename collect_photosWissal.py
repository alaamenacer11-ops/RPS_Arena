
import cv2
import os

from camera import open_camera, get_frame, draw_box, get_hand_crop

# Folder to save training images
DATA_DIR = "data/webcam"

LABELS = {
    "r": "rock",
    "p": "paper",
    "s": "scissors"
}


def collect_photos():
    cap = open_camera()

    if cap is None:
        return

    for label in LABELS.values():
        os.makedirs(os.path.join(DATA_DIR, label), exist_ok=True)

    print("Press r = rock, p = paper, s = scissors")
    print("Press q to quit")

    while True:
        frame = get_frame(cap)

        if frame is None:
            print("Could not read camera frame.")
            break

        # Temporary box coordinates until shared config is integrated
        BOX = (350, 100, 600, 350)

        display_frame = draw_box(frame.copy(), BOX)
        cv2.imshow("Photo Collection", display_frame)

        key = cv2.waitKey(1) & 0xFF

        if key in LABELS:
            label = LABELS[chr(key)]
            crop = get_hand_crop(frame, BOX)

            if crop.size == 0:
                print("Invalid crop. Image not saved.")
                continue

            folder = os.path.join(DATA_DIR, label)
            count = len(os.listdir(folder))

            path = os.path.join(folder, f"{label}_{count + 1}.jpg")
            cv2.imwrite(path, crop)

            print(f"Saved: {path}")

        elif key == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    collect_photos()
