import os
import cv2
import config
from camera import open_camera, read_frame, draw_box, get_hand_crop

DATA_DIR = "data/webcam"
KEYS = {ord("r"): "rock", ord("p"): "paper", ord("s"): "scissors", ord("n"): "nothing"}
#Refrence:Python OS Path Functions
#https://docs.python.org/3/library/os.path.html
#modifications:check whether a filename already exists and selects the next available number to avoid overwriting previously used images
def next_free_path(folder, label):
    n = 1
    while True:
        path = os.path.join(folder, f"{label}_{n}.jpg")
        if not os.path.exists(path):
            return path
        n += 1

#Refreces:OpenCv documentations:https://docs.opencv.org/4.x
#python OS Module:https:docs.python.org/3/library/os.html
#implementation:Uses the camera functions from camera.py to capture and collect labeled hand images
def collect_photos():
    cap = open_camera()
    if cap is None:
        return
    #creates a seprate folder for each image label
    #exist_ok=True allows the program to continue if the folder already exists
    for label in KEYS.values():
        os.makedirs(os.path.join(DATA_DIR, label), exist_ok=True)

        print("r = rock, p = paper, s = scissors, n = nothing, q = quit")

    while True:
        frame = read_frame(cap)
        if frame is None:
            print("Could not read camera frame.")
            break
        #Refrences:OpenCV image display functions
        #https://docs.openCV.org/4.x/
        cv2.imshow("Photo Collection", draw_box(frame.copy(), config.BOX))
        #Reference:OpenCV keyboard event handling
        #https://docs.opeCV.org/4.x/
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
            #Refrence:OpenCV image writing dicumentation
            #https://openCV.org/read-display-and-write-and-image-using-openCV/

            #implementation:Saves each cropped hand image in the folder corresponding to its selected label
            cv2.imwrite(path, crop)
            print("Saved:", path)

    cap.release()
    cv2.destroyAllWindows()

#Allows the photo collection function to run
#when this file is exected directly 
if __name__ == "__main__":
    collect_photos()