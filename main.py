import time
import cv2
import numpy as np
import camera
import config
import overlay
from game import Game
from ai_opponent import ai_choose, get_stats, load_history, save_history
from leaderboard import save_result, top_players

move={ord("r"): "rock", ord("p"): "paper", ord("s"): "scissors"}
timeof_result=2      # The time remains displayed on the screen to show result
timeof_over=6   # The time remains displayed on the screen after game over
ENTER_KEY=13   #13is the key code for Enter


def select(options, back=False):#allow people to choose menu using keyboard and select an option by pressing Enter 
    selected=0
    while True:
        frame=np.zeros((480, 640, 3), np.uint8)#a 480*640 black canvas was created using NumPy
        overlay.draw_menu(frame, options, selected)
        hint="W/S=move   ENTER=choose"
        if back:
            hint+="   ESC=back"
        overlay.center_text(frame, hint, 450, 0.6, config.COLORS["text"])
        #I just learn how to use cv2 in this video Link:https://www.bilibili.com/video/BV14A411C7ZE/?spm_id_from=333.788.videopod.episodes&vd_source=dd68adc8634a9ae09b8dcefaaf9810ac&p=4
        cv2.imshow(config.WINDOW_NAME, frame)

        key=cv2.waitKey(50) & 0xFF  #"50":wait for 50ms, "& 0xFF":extracts the lower 8 bits of the key press return value, making key codes easier to process consistently
        if key == ord("w"):
            selected=selected - 1
            if selected < 0:
                selected=len(options) - 1
        elif key == ord("s"):
            selected=selected + 1
            if selected >= len(options):
                selected=0
        elif key == ENTER_KEY:
            cv2.destroyAllWindows()
            return selected
        elif key == 27 and back:  #27 is the key code for ESC
            cv2.destroyAllWindows()
            return None

def menu():
    options=["Play game", "Leaderboard", "Quit"]
    choice=select(options)+1
    choice=str(choice)
    return choice

def choose_difficulty():
    choice=select(["Easy", "Hard"], back=True)
    if choice is None:
        return None
    if choice == 0:
        return "easy"
    return "hard"


def show_leaderboard(): #show the leaderboard with the top5
    scores=top_players(5)
    frame=np.zeros((480, 640, 3), np.uint8)
    overlay.draw_leaderboard(frame, scores)
    if len(scores) == 0:
        overlay.center_text(frame, "No scores yet.", 250, 0.9, config.COLORS["text"])
    overlay.center_text(frame, "Press any key to go back", 465, 0.6, config.COLORS["text"])
    cv2.imshow(config.WINDOW_NAME, frame)
    cv2.waitKey(0) #wait for player enter any keys and then continuous
    cv2.destroyAllWindows()


def keyboard(game):#when camera or the model is not available, changing to use keyboard 
    print("Keyboard mode: r=rock, p=paper, s=scissors")
    moves={"r": "rock", "p": "paper", "s": "scissors"}
    while not game.is_over():
        key=input(f"Round {game.round_no + 1} - your move (r/p/s): ").strip()
        key=key.lower()
        if key not in moves:
            print("Invalid key. Please type 'r', 'p' or 's'.")
            continue
        player_move=moves[key]  #transfer the keys to rock/paper/scissors
        ai_move=ai_choose(game.past + game.history, game.difficulty)
        result=game.play_round(player_move, ai_move)  #compare the gesture and get result
        print(f"You: {player_move} | AI: {ai_move} -> {result}")
        print(f"Score  You {game.player_score} : {game.ai_score} AI")


def camera_game(game, cap, predict_move):#plays the game with the webcam. SPACE starts a round, R/P/S also work, Q quits.
    state="waiting" #"state":track what state the game is currently in
    state_start=time.time()
    player_gesture=None
    confidence=0.0
    last_player=None
    last_conf=0.0
    last_ai=None
    last_result=None

    while True:
        frame=camera.read_frame(cap)
        if frame is None:
            print("Can not read camera frame.")
            return False  # camera failed, play_game switches to keyboard mode

        crop=camera.get_hand_crop(frame)
        if crop.size > 0:
            image=camera.preprocess(crop)
            player_gesture, confidence=predict_move(image)
            player_gesture=camera.smooth(player_gesture)   # reduce mistakes

        key=cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            return True

        now=time.time() 
        locked_move=None
#Adapted from:https://codesignal.com/learn/courses/polishing-your-first-pygame-game/lessons/building-pygame-game-states
        if state == "waiting":#In my code I change "playing","start" to "waiting","countdown" and add something in my own
            if key == ord(" "): #if player enter space, then start countdown
                state="countdown"
                state_start=now
                last_player=None          
            elif key in move:
                locked_move=move[key]
                confidence=None #added by ahmed(if we used keyboard the confidence is none)
        elif state == "countdown":
            if now - state_start >= config.COUNTDOWN_SECONDS:
                locked_move=player_gesture
                if locked_move not in config.MOVES:
                    print("Hand not recognised, try again.")
                    state="waiting"
                    state_start=now


        elif state == "result":
            if now - state_start >= timeof_result:
                if game.is_over():
                    state="game_over" 
                else:
                    state="waiting"
                state_start=now

        elif state == "game_over":
            if now - state_start >= timeof_over or key == ord(" "): #enter space,then exit
                return True

        #check the gesture is effective or not
        if locked_move in config.MOVES:
            ai_move=ai_choose(game.past + game.history, game.difficulty)
            last_result=game.play_round(locked_move, ai_move)
            last_player=locked_move
            last_conf=confidence
            last_ai=ai_move
            state="result"
            state_start=now

        
        if state == "game_over":
            overlay.draw_game_over(frame, game.get_winner(), get_stats(game.history))
        else:
            overlay.draw_box(frame)
            overlay.draw_round_info(frame, game.round_no + 1, game.player_score, game.ai_score)
            if last_player is not None:
                overlay.draw_moves(frame, last_player, last_conf, last_ai)
            if state == "countdown":
                seconds_left=config.COUNTDOWN_SECONDS - int(now - state_start)
                overlay.draw_countdown(frame, max(1, seconds_left))
            elif state == "result":
                overlay.draw_result(frame, last_result)
            elif state == "waiting":
                overlay.center_text(frame, "SPACE=play   R/P/S=keyboard   Q=quit", 465, 0.6, config.COLORS["text"])
                if player_gesture == "nothing":
                    overlay.center_text(frame, "Put your hand in the box", 430, 0.7, config.COLORS["draw"])

        cv2.imshow(config.WINDOW_NAME, frame)


def play_game(player):#Run one full game and save the player's score.
    level=choose_difficulty()
    if level is None:
        return None
    game=Game(player, config.BEST_OF, level)#create a new object and import name,history,level
    game.past=load_history(player)

    cap=camera.open_camera()
    predict_move=None
    if cap is not None:
        # Adapted from: https://www.bilibili.com/video/BV13W3LzGEjR/
        #it is just a teaching video and I learn how to use try and exception from this video
        try:
            from model import predict_move
        except Exception as error:   # model file or TensorFlow missing and then do this
            print("Model could not be loaded:", error)
            cap.release()
            cap=None

    camera_ok=False
    if cap is not None:
        camera_ok=camera_game(game, cap, predict_move)
        cap.release()
        cv2.destroyAllWindows()

    if not camera_ok:
        print("Switching to keyboard mode.")
        keyboard(game)      # continues from the current score

    save_history(player, game.history)

    if not game.is_over():
        print("Game stopped before the end.")
        return None

    winner=game.get_winner()
    if winner == "player":
        print("You won the game!")
    else:
        print("AI wins! Don't be discouraged. Keep trying!")
    print(get_stats(game.history)["habit"])
    save_result(player, winner == "player", game.difficulty)


    
print("Welcome to RPS Arena!")
player=input("Enter your name: ")
if player.strip()=="":
    player="Player"
else:
    player=player.strip()
print("Hello", player)

while True:
    choice=menu()
    if choice == "1":
        play_game(player)
    elif choice == "2":
        show_leaderboard()
    else:
        print("Thank you for playing! Goodbye...")
        break
