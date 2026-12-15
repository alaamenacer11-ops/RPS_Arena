from ai_opponent import ai_choose,get_starts
import cv2
import overlay
import camera
import config

print("Welcome to RPS Arena!")
player=input("Enter your name:")
print("Hello ",player)

def menu():
    print("1.Play game")
    print("2.Leaderboard")
    print("3.Quit")
def play_game():
    from model import predict_move

    cap=camera.open_camera()#open camera and save object in cap
    if cap is None:#if we can't open it finish this function
        print("Camera can not be opened.")
        return

    history=[]#a list of the player’s previous moves.
    player_gesture=None#the move the model most recently recognized.
    confidence=0.0#how confident the model is in that prediction.
    deplayer_gesture=None#a saved copy of the player’s move when the round is confirmed.
    deconfidence=0.0#the confidence value for that confirmed move.
    ai_move=None

    while True:
        frame=camera.read_frame(cap)#capture a frame from camera
        if frame is None:
            print("Can not read camera frame.")
            break
        #same as the code in camera.py
        crop=camera.get_hand_crop(frame)#use function to crop the hand region
        if crop.size>0:#if we crop correctly
            image=camera.preprocess(crop)#cut photo to the form the model need
            player_gesture,confidence=predict_move(image)#pass the image to the model for prediction and receive the predicted gesture
            player_gesture=camera.smooth(player_gesture)#reduce mistakes
        overlay.draw_box(frame)
        overlay.draw_round_info(frame,len(history)+1,0,0)#call the hand bounding box and scoredboard functions from the overlay module
        if deplayer_gesture is not None and ai_move is not None:
            overlay.draw_moves(
                frame,deplayer_gesture,deconfidence,ai_move
            )

        cv2.imshow(config.WINDOW_NAME,frame)
        abc=cv2.waitkey(1)#abd means alphabet
        if abc==ord("q"):#quit the loop
            break
        if abc==ord(" ")and player_gesture in config.MOVES:
            deplayer_gesture=player_gesture
            deconfidence=confidence
            ai_move=ai_choose(history,difficulty="hard")
            history.append(deplayer_gesture)
    cap.release()#release the camera when the loop ends
    cv2.destroyAllWindows()#close openCV
                   


    

running=True
while running:
    menu()
    choice=input("Enter your choice:")
    if choice=="1":
        print("Let's start the game!")
        play_game()
    elif choice=="2":
        print("Open leaderboard...")
    elif choice=="3":
        print("Thank you for playing! Goodbye...")
        running=False
    else:
        print("Invalid choice. Please choose again.")


