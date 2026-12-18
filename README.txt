Project Introduction

Our project is called RPS_Arena. It aims to develop an AI-powered interactive Rock-Paper-Scissors game, allowing users to interact and play against AI directly through different hand gestures.

Requirement

The environments and libraries required to run the program are:
tensorflow
tensorflow-datasets
opencv-python
numpy
matplotlib
scikit-learn

Installation

1. Press the Windows key + R at the same time.
2. Type cmd and press Enter.
3. Copy and paste the following command:

pip install tensorflow tensorflow-datasets opencv-python numpy matplotlib scikit-learn

How to run

Our game uses a camera and CNN for hand gesture recognition, allowing players to compete against AI in a Rock-Paper-Scissors game.

1. Download Model_4_classes.h5 from our Google Drive link and put it
   in the "models" folder.
2. Open the RPS_Arena folder, click the address bar, type cmd and
   press Enter.
3. Type:  python main.py
Python 3.11 or 3.12 (TensorFlow does not support newer versions yet).

Team members' work

Adem SASSI     Model :   train_model.py, model.py
Wissal Samti    Webcam :   camera.py, collect_photos.py
Ahmd Harrabi Overlay :  overlay.py
Felita Delfina Soesanto   Game:  game.py, leaderboard.py, evaluate.py
Alaa Menacer    Adaptive AI :   ai_opponent.py
Duan Yingshu    Integration :  main.py, README.txt, requirements.txt（requirenment is
in README.txt）

Control (How to Operate the Game)

Click Run on main.py, then enter your name in the terminal and press Enter.

When the main menu appears, use W and S to move between “Play game,” “Leaderboard,” and “Quit.” W moves up, and S moves down. Press Enter to confirm your choice. After selecting “Play game,” choose a difficulty the same way. In Easy mode, the AI plays randomly. In Hard mode, it remembers your habits to make the game more challenging.

The camera will then open. Place your hand inside the white box and press Space to start the countdown. Show rock, paper, or scissors before the countdown ends. Your gesture locks in at 0. If you don’t make a gesture in time, the game ends. The AI then makes its move, and the game displays the round result. Press Space to start the next round.

If the camera doesn’t recognize your gesture, you can press R for rock, P for paper, or S for scissors. Press Q at any time to quit.

The game is best of five: the first player to win three rounds wins. At the end, the game displays the winner and your gesture statistics. Press Space or wait six seconds to return to the menu. Your score is saved automatically.

To see the top five scores, select “Leaderboard” from the menu, then press any key to return. If the camera or model fails to load, the game automatically switches to keyboard mode. For each round, type r, p, or s, then press Enter to play.







