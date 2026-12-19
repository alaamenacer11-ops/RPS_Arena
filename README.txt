		RPS ARENA - User Manual
      AIT102 Python and TensorFlow Programming - Final Project


1) INTRODUCTION

RPS Arena is a Rock Paper Scissors game you play against an AI using your webcam. A TensorFlow network recognises your hand gesture, and the AI plays back depending on the mode: 
  In easy mode the AI picks random moves.
  In Hard mode the AI learns your habits (even from different games) and tries to beat them.

Features: live gesture recognition, Easy/Hard modes, on-screen emoji and score overlay, leaderboard with points, end-of-game statistics, and keyboard mode if no camera is available.


2) REQUIREMENTS

  - A computer with a webcam or a keyboard
  - Python 3.11 or 3.12 so TensorFlow works
  - The libraries in requirements.txt: tensorflow, tensorflow-datasets, opencv-python, numpy, matplotlib, scikit-learn
  - The model file models/rps_model.h5


10)INSTALLATION
  1. Open a terminal in the RPS_Arena folder (Windows: click the folder's address bar, type cmd, press Enter).
  2. Run: pip install -r requirements.txt
  3. Download our fine-tuned model and put it in the models folder. It must be named rps_model.h5:

     https://drive.google.com/file/d/1-i9ttfkMKh1FpASsNwbAAZrOBYPhN1IU/view
     
     If that link does not work, you can use the original model from before our fine-tuning. Download Model_4_classes.h5 using the link in the README of this page, then rename it to rps_model.h5:

     https://github.com/Data-Science-Community-SRM/Hand-Gesture-Recognition-Rock-Paper-Scissor



3) HOW TO RUN

Run python main.py

Type your name and press Enter. Use the same name every time as your points and moves history are saved under it.


4) HOW TO PLAY

Press(focus) on the running window first.

Menu:  W/S=move,  ENTER=choose

  - If you chose play:

	Pick the difficulty and wait for the webcam to launch.
	
  	    1. Press SPACE to start a 3-second countdown.
            2. Put your hand in the box before the countdown ends.
  	    3. Show rock, paper or scissors and hold it still. When the count reaches zero, it reads your move.
  	    4. The AI plays. A banner shows both moves as emoji, with a ring: green = winner, red = loser, yellow = draw. It also shows how sure the model was about your gesture (%).
  	    5. Wait a bit and press SPACE for the next round.

  	R/P/S :     play with the keyboard instead and it'll be shown as (key) instead of the model's confidence
  	Q     :     quit at any time

	If no hand is recognised, the round is not counted you can just try again. The game is best of five (first to win 3 times). At the end you see the winner and the game summary. 	Press SPACE or wait 6 seconds to return to the menu.

	If the camera or model cannot load, the game switches to keyboard mode: type r, p or s in the terminal and press Enter.

	Tips: use good light and a plain background, keep your whole hand in the box, hold paper flat with all fingers open, and spread scissors' two fingers apart.

	After each game, the player's stats are saved to data/history.json

  - If you chose leaderboard:
	
	A window will pop showing top 5 players ranked by score
	
	


5) HOW IT WORKS

Recognition: the camera image in the box is resized to 150 x 150 and sent to a CNN (InceptionV3, fine-tuned on our own webcam photos). It picks one of four labels: nothing, paper, rock or scissors. Below 60% confidence it counts as "no hand". On 120 test photos it scored 96.7% before fine-tuning and 98.3% after (see graphs/).

AI: in Easy mode it plays randomly. In Hard mode it guesses your next move from what you usually play after your last move, and plays the move that beats it (20% of the time it plays randomly). Your moves are saved in data/history.json so it remembers you next game by your name.

Leaderboard: an Easy win gives 1 point, a Hard win 2 points. The top 5 players are shown with points and wins/games played (saved in data/leaderboard.json, created automatically).


6) PROJECT FILES

  main.py            starts the game (menus, game loop)
  config.py          shared settings
  camera.py          webcam capture and image preparation
  model.py           loads the CNN and predicts the gesture
  overlay.py         everything drawn on screen
  game.py            rounds, scores and winner
  ai_opponent.py     Easy and Hard AI, move history
  leaderboard.py     saves results and ranks players
  collect_photos.py  tool: take webcam photos for training/testing
  fine_tune.py       tool: fine-tune the model on webcam photos
  evaluate.py        tool: accuracy and confusion matrix
  train_model.py     original training script (Google Colab)
  assets/            emoji pictures
  models/            the trained model
  graphs/            confusion matrices before/after fine-tuning

The tools are not needed to play.


7) TROUBLESHOOTING

  "No module named ..."       pip install -r requirements.txt
  "Model could not be loaded" check models/rps_model.h5 exists
  TensorFlow won't install    use Python 3.11 or 3.12
  Camera doesn't open         close other apps using the camera


8) TEAM

  Adem Sassi               Model        train_model.py, model.py
  Wissal Samti             Webcam       camera.py, collect_photos.py
  Ahmed Harrabi            Overlay      overlay.py
  Felita Delfina Soesanto  Game         game.py, leaderboard.py, evaluate.py
  Alaa Menacer             Adaptive AI  ai_opponent.py
  Duan Yingshu             Integration  main.py, README.txt, requirements.txt


9) CREDITS AND SOURCES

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
