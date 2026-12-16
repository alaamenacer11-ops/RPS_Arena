import time
import cv2
import overlay
import camera
import config
from ai_opponent import ai_choose, get_stats
from game import Game
from leaderboard import save_score, top_scores
import numpy as np

KEY_TO_MOVE = {ord("r"): "rock", ord("p"): "paper", ord("s"): "scissors"}  # keyboard fallback keys
RESULT_SECONDS = 2      # how long "You win / You lose" stays on screen
GAME_OVER_SECONDS = 6   # how long the game over screen stays


print("Welcome to RPS Arena!")
player = input("Enter your name:")
print("Hello ", player)


def menu():
    """Show the menu in a window and return "1", "2" or "3"."""
    options = ["Play game", "Leaderboard", "Quit"]
    selected = 0
    while True:
        frame = np.zeros((480, 640, 3), np.uint8)
        overlay.draw_menu(frame, options, selected)
        overlay.center_text(frame, "W/S = move   ENTER = choose", 450, 0.6, config.COLORS["text"])
        cv2.imshow(config.WINDOW_NAME, frame)

        key = cv2.waitKey(0) & 0xFF
        if key == ord("w"):
            selected = (selected - 1) % len(options)
        elif key == ord("s"):
            selected = (selected + 1) % len(options)
        elif key == 13:                      # Enter
            cv2.destroyAllWindows()
            return str(selected + 1)
        elif key in (ord("1"), ord("2"), ord("3")):
            cv2.destroyAllWindows()
            return chr(key)


def choose_difficulty():
    """Show Easy/Hard in a window and return "easy" or "hard"."""
    options = ["Easy", "Hard"]
    selected = 0
    while True:
        frame = np.zeros((480, 640, 3), np.uint8)
        overlay.draw_menu(frame, options, selected)
        overlay.center_text(frame, "W/S = move   ENTER = choose", 450, 0.6, config.COLORS["text"])
        cv2.imshow(config.WINDOW_NAME, frame)

        key = cv2.waitKey(0) & 0xFF
        if key == ord("w"):
            selected = (selected - 1) % len(options)
        elif key == ord("s"):
            selected = (selected + 1) % len(options)
        elif key == 13:                      # Enter
            cv2.destroyAllWindows()
            return options[selected].lower()


def show_leaderboard():
    """Show the top 5 scores in a window."""
    scores = top_scores(5)
    frame = np.zeros((480, 640, 3), np.uint8)   # black background
    overlay.draw_leaderboard(frame, scores)
    if len(scores) == 0:
        overlay.center_text(frame, "No scores yet.", 250, 0.9, config.COLORS["text"])
    cv2.imshow(config.WINDOW_NAME, frame)
    cv2.waitKey(0)              # wait for any key
    cv2.destroyAllWindows()


def keyboard_game(game):
    """Plays the game in the terminal when the camera or the model is not available."""
    print("Keyboard mode: type r = rock, p = paper, s = scissors")
    while not game.is_over():
        key = input(f"Round {game.round_no + 1} - your move (r/p/s): ").strip().lower()
        if key not in ("r", "p", "s"):
            print("Type r, p or s")
            continue
        player_move = {"r": "rock", "p": "paper", "s": "scissors"}[key]
        ai_move = ai_choose(game.history, game.difficulty)  # the AI decides before the move is added
        result = game.play_round(player_move, ai_move)
        print(f"You: {player_move} | AI: {ai_move} -> {result}")
        print(f"Score  You {game.player_score} : {game.ai_score} AI")


def camera_game(game, cap, predict_move):
    """Plays the game with the webcam. SPACE starts a round, R/P/S also work, Q quits."""
    state = "waiting"          # waiting -> countdown -> result -> ... -> game_over
    state_start = time.time()
    player_gesture, confidence = None, 0.0   # what the model sees right now
    last_player, last_conf, last_ai, last_result = None, 0.0, None, None
    quit_game = False

    while True:
        frame = camera.read_frame(cap)  # capture a frame from camera
        if frame is None:
            print("Can not read camera frame.")
            return False                # tell play_game the camera failed

        crop = camera.get_hand_crop(frame)  # crop the hand region
        if crop.size > 0:
            image = camera.preprocess(crop)                     # prepare the photo for the model
            player_gesture, confidence = predict_move(image)    # model prediction
            player_gesture = camera.smooth(player_gesture)      # reduce mistakes

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            quit_game = True
            break

        now = time.time()
        locked_move = None

        if state == "waiting":
            if key == ord(" "):
                state, state_start = "countdown", now
            elif key in KEY_TO_MOVE:
                locked_move = KEY_TO_MOVE[key]  # keyboard fallback

        elif state == "countdown":
            seconds_left = config.COUNTDOWN_SECONDS - int(now - state_start)
            if seconds_left <= 0:
                locked_move = player_gesture   # lock the move the model sees now
                if locked_move not in config.MOVES:
                    print("Hand not recognised, try again.")
                    state, state_start = "waiting", now

        elif state == "result":
            if now - state_start >= RESULT_SECONDS:
                state = "game_over" if game.is_over() else "waiting"
                state_start = now

        elif state == "game_over":
            if now - state_start >= GAME_OVER_SECONDS or key == ord(" "):
                break

        # a move was locked: play the round
        if locked_move is not None:
            ai_move = ai_choose(game.history, game.difficulty)   # the AI decides before the move is added
            last_result = game.play_round(locked_move, ai_move)
            last_player, last_conf, last_ai = locked_move, confidence, ai_move
            state, state_start = "result", now

        # ---------- drawing ----------
        if state == "game_over":
            overlay.draw_game_over(frame, game.get_winner(), get_stats(game.history))
        else:
            overlay.draw_box(frame)
            overlay.draw_round_info(frame, game.round_no + 1, game.player_score, game.ai_score)
            if last_player is not None:
                overlay.draw_moves(frame, last_player, last_conf, last_ai)
            if state == "countdown":
                overlay.draw_countdown(frame, max(1, config.COUNTDOWN_SECONDS - int(now - state_start)))
            if state == "result":
                overlay.draw_result(frame, last_result)
            if state == "waiting":
                cv2.putText(frame, "SPACE = play   R/P/S = keyboard   Q = quit", (15, 465),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, config.COLORS["text"], 2)

        cv2.imshow(config.WINDOW_NAME, frame)

    return not quit_game or game.is_over()


def play_game():
    difficulty = choose_difficulty()
    game = Game(player, config.BEST_OF, difficulty)

    # try the camera + model; if anything is missing, use keyboard mode
    cap = camera.open_camera()
    predict_move = None
    if cap is not None:
        try:
            from model import predict_move
        except Exception as error:  # model file or TensorFlow missing
            print("Model could not be loaded:", error)
            cap.release()
            cap = None

    if cap is not None:
        camera_game(game, cap, predict_move)
        cap.release()
        cv2.destroyAllWindows()
        if not game.is_over():
            print("Game stopped before the end.")
            return
    else:
        print("Switching to keyboard mode.")
        keyboard_game(game)

    # ---------- end of the game ----------
    winner = game.get_winner()
    if winner == "player":
        print("You won the game!")
    elif winner == "ai":
        print("The AI won!")
    else:
        print("It's a draw!")
    print(get_stats(game.history)["habit"])
    save_score(player, game.player_score)


running = True
while running:
    choice = menu()
    if choice == "1":
        print("Let's start the game!")
        play_game()
    elif choice == "2":
        show_leaderboard()
    elif choice == "3":
        print("Thank you for playing! Goodbye...")
        running = False
    else:
        print("Invalid choice. Please choose again.")
