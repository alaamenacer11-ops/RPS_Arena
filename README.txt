RPS ARENA - User Manual
AIT102 Python and TensorFlow Programming - Final Project


1) INTRODUCTION

RPS Arena is a Rock Paper Scissors game you play against an AI using your webcam.
A TensorFlow network recognises your hand gesture, and the AI plays back.

  Easy mode: the AI picks random moves.
  Hard mode: the AI learns your habits, even from earlier games, and tries to beat them.

Features: live gesture recognition, Easy and Hard modes, on-screen emoji and scores,
a leaderboard with points, end-of-game statistics, and a keyboard mode for when no
camera is available.


2) REQUIREMENTS

  - A computer with a webcam (or just a keyboard)
  - Python 3.11 or 3.12
  - The libraries in requirements.txt: tensorflow, tensorflow-datasets,
    opencv-python, numpy, matplotlib, scikit-learn
  - The trained model file: models/rps_model.h5


3) INSTALLATION

  1. Open the RPS_Arena folder, click the address bar, type cmd and press Enter.
  2. Run:  pip install -r requirements.txt
  3. Download our fine-tuned model and put it in the models folder. It must be
     named rps_model.h5:
     https://drive.google.com/file/d/1-i9ttfkMKh1FpASsNwbAAZrOBYPhN1IU/view
     If that link does not work, you can use the original model from before our
     fine-tuning. Download Model_4_classes.h5 using the link in the README of this
     page, then rename it to rps_model.h5:
     https://github.com/Data-Science-Community-SRM/Hand-Gesture-Recognition-Rock-Paper-Scissor


4) HOW TO RUN

  1. In the same window, run:  python main.py
  2. Type your name and press Enter. Use the same name every time, because your
     points and move history are saved under it.


5) HOW TO PLAY

Click on the game window first so that it receives your key presses.

Menu
  W / S     move up / down
  ENTER     choose
  ESC       go back (on the difficulty screen)

Playing a round
  1. Choose "Play game", then Easy or Hard. The camera opens.
  2. Press SPACE to start the 3-second countdown.
  3. Hold rock, paper or scissors inside the white box until the countdown ends.
  4. The AI plays, and a banner shows both moves and scores. The ring around each
     emoji is green for the winner, red for the loser and yellow for a draw. The
     percentage shows how sure the model was about your gesture.
  5. After about 2 seconds, press SPACE for the next round.

Other keys
  R / P / S   play rock / paper / scissors with the keyboard instead.
              The banner then shows (key) instead of a percentage.
  Q           quit the game at any time

If no hand is recognised, the round is not counted and you can try again.

The game is best of five: the first to win 3 rounds wins. At the end you see the
winner and your gesture statistics. Press SPACE or wait 6 seconds to return to the menu.

If the camera or the model cannot load, the game switches to keyboard mode: type
r, p or s in the terminal and press Enter.

Leaderboard
  Choose "Leaderboard" in the menu to see the top 5 players. Press any key to go back.

Tips: use good light and a plain background, keep your whole hand in the box, hold
paper flat with all fingers open, and spread the two scissors fingers apart.


6) HOW IT WORKS

Recognition: the camera image inside the box is resized to 150 x 150 and sent to a CNN
(InceptionV3, fine-tuned on our own webcam photos). It picks one of four labels:
nothing, paper, rock or scissors. Below 60% confidence the result counts as "nothing".
On 120 test photos it scored 96.7% before fine-tuning and 98.3% after.

AI: in Hard mode it looks at what you usually play after your last move and plays the
move that beats it. 20% of the time it plays randomly, so it stays hard to predict.
Your last 200 moves are saved in data/history.json.

Leaderboard: an Easy win gives 1 point and a Hard win gives 2. Results are saved in
data/leaderboard.json, which is created automatically.


7) PROJECT FILES

  main.py            starts the game (menus, game loop)
  config.py          shared settings
  camera.py          webcam capture and image preparation
  model.py           loads the CNN and predicts the gesture
  overlay.py         everything drawn on screen
  game.py            rounds, scores and winner
  ai_opponent.py     Easy and Hard AI, move history
  leaderboard.py     saves results and ranks players
  collect_photos.py  tool: take webcam photos for training and testing
  train_model.py     tool: train the model
  fine_tune.py       tool: fine-tune the model on webcam photos
  evaluate.py        tool: accuracy and confusion matrix
  assets/            emoji pictures (simple shapes are drawn if they are missing)
  models/            the trained model
  graphs/            training and evaluation graphs

The tools are not needed to play.


8) TROUBLESHOOTING

  "No module named ..."         run pip install -r requirements.txt
  "Model could not be loaded"   check that models/rps_model.h5 exists
  TensorFlow won't install      use Python 3.11 or 3.12
  Camera doesn't open           close other apps that use the camera


9) TEAM

  Adem Sassi               Model        train_model.py, model.py
  Wissal Samti             Webcam       camera.py, collect_photos.py
  Ahmed Harrabi            Overlay      overlay.py
  Felita Delfina Soesanto  Game         game.py, leaderboard.py, evaluate.py
  Alaa Menacer             Adaptive AI  ai_opponent.py
  Duan Yingshu             Integration  main.py, README.txt, requirements.txt


10) CREDITS AND SOURCES

Adapted code is marked in the source files with its URL.

  Emoji icons: Twemoji, https://github.com/twitter/twemoji (CC-BY 4.0)
  Banner layout adapted from dipesg's Rock Paper Scissors game: https://dipesg.github.io/All-AI/computer%20vision%20games/computer%20vision%20projects/2022/07/20/rock.html
  Transparent overlays: https://pyimagesearch.com/2016/03/07/transparent-overlays-with-opencv/
  Alpha blending: https://learnopencv.com/alpha-blending-using-opencv-cpp-python
  OpenCV drawing: https://docs.opencv.org/4.x/dc/da5/tutorial_py_drawing_functions.html
  Saving/loading models: https://www.tensorflow.org/tutorials/keras/save_and_load
  Confusion matrix: https://scikit-learn.org/stable/modules/generated/sklearn.metrics.ConfusionMatrixDisplay.html
  JSON files: https://docs.python.org/3/library/json.html
  Game loop idea: https://www.bilibili.com/video/BV13W3LzGEjR/
  rps_model.h5: https://github.com/Data-Science-Community-SRM/Hand-Gesture-Recognition-Rock-Paper-Scissor
