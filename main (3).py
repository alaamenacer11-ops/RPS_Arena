import time
import cv2
import numpy as np
import overlay
import camera
import config
from ai_opponent import ai_choose, get_stats
from game import Game
from leaderboard import save_score, top_scores

KEY_TO_MOVE = {ord("r"): "rock", ord("p"): "paper", ord("s"): "scissors"}
RESULT_SECONDS = 2
GAME_OVER_SECONDS = 6


print("Welcome to RPS Arena!")
player = input("Enter your name:")
print("Hello ", player)


def choose_from(options):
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
        elif key == 13:
            cv2.destroyAllWindows()
            return selected
        elif ord("1") <= key < ord("1") + len(options):
            cv2.destroyAllWindows()
            return key - ord("1")


def menu():
    return str(choose_from(["Play game", "Leaderboard", "Quit"]) + 1)


def choose_difficulty():
    return ["easy", "hard"][choose_from(["Easy", "Hard"])]


def show_leaderboard():
    scores = top_scores(5)
    frame = np.zeros((480, 640, 3), np.uint8)
    overlay.draw_leaderboard(frame, scores)
    if len(scores) == 0:
        overlay.center_text(frame, "No scores yet.", 250, 0.9, config.COLORS["text"])
    overlay.center_text(frame, "Press any key", 460, 0.6, config.COLORS["text"])
    cv2.imshow(config.WINDOW_NAME, frame)
    cv2.waitKey(0)
    cv2.destroyAllWindows()


def keyboard_game(game):
    print("Keyboard mode: type r = rock, p = paper, s = scissors, q = quit")
    while not game.is_over():
        key = input(f"Round {game.round_no + 1} - your move (r/p/s): ").strip().lower()
        if key == "q":
            return
        if key not in ("r", "p", "s"):
            print("Type r, p or s")
            continue
        player_move = {"r": "rock", "p": "paper", "s": "scissors"}[key]
        ai_move = ai_choose(game.history, game.difficulty)
        result = game.play_round(player_move, ai_move)
        print(f"You: {player_move} | AI: {ai_move} -> {result}")
        print(f"Score  You {game.player_score} : {game.ai_score} AI")


def camera_game(game, cap, predict_move):
    state = "waiting"
    state_start = time.time()
    player_gesture, confidence = None, 0.0
    last_player, last_conf, last_ai, last_result = None, 0.0, None, None

    while True:
        frame = camera.read_frame(cap)
        if frame is None:
            print("Can not read camera frame.")
            return "camera_failed"

        crop = camera.get_hand_crop(frame)
        if crop.size > 0:
            image = camera.preprocess(crop)
            player_gesture, confidence = predict_move(image)
            player_gesture = camera.smooth(player_gesture)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            return "quit"

        now = time.time()
        locked_move = None

        if state == "waiting":
            if key == ord(" "):
                state, state_start = "countdown", now
            elif key in KEY_TO_MOVE:
                locked_move = KEY_TO_MOVE[key]

        elif state == "countdown":
            if config.COUNTDOWN_SECONDS - int(now - state_start) <= 0:
                locked_move = player_gesture
                if locked_move not in config.MOVES:
                    print("Hand not recognised, try again.")
                    locked_move = None
                    state, state_start = "waiting", now

        elif state == "result":
            if now - state_start >= RESULT_SECONDS:
                state = "game_over" if game.is_over() else "waiting"
                state_start = now

        elif state == "game_over":
            if now - state_start >= GAME_OVER_SECONDS or key == ord(" "):
                return "finished"

        if locked_move is not None:
            ai_move = ai_choose(game.history, game.difficulty)
            last_result = game.play_round(locked_move, ai_move)
            last_player, last_conf, last_ai = locked_move, confidence, ai_move
            state, state_start = "result", now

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


def play_game():
    difficulty = choose_difficulty()
    game = Game(player, config.BEST_OF, difficulty)

    cap = camera.open_camera()
    predict_move = None
    if cap is not None:
        try:
            from model import predict_move
        except Exception as error:
            print("Model could not be loaded:", error)
            cap.release()
            cap = None

    if cap is not None:
        status = camera_game(game, cap, predict_move)
        cap.release()
        cv2.destroyAllWindows()
        if status == "quit":
            print("Game stopped before the end.")
            return
        if status == "camera_failed" and not game.is_over():
            print("Switching to keyboard mode.")
            keyboard_game(game)
    else:
        print("Switching to keyboard mode.")
        keyboard_game(game)

    if not game.is_over():
        print("Game stopped before the end.")
        return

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
