RPS Arena - a webcam game against an AI that learns you
AIT102 Python Final Project

WHAT IT DOES
  Show your hand to the webcam. A CNN we trained reads rock, paper or scissors
  live, and an AI plays back. The AI learns your habits and starts beating you.
  Score overlay, Easy/Hard difficulty, leaderboard and end-of-game stats.

INSTALL  (Python 3.11)
  pip install -r requirements.txt

RUN
  python main.py

CONTROLS
  (P6 fills this in)

TEAM
  P1 Model ........ ______________   train_model.py, model.py
  P2 Webcam ....... ______________   camera.py, collect_photos.py
  P3 Overlay ...... ______________   overlay.py
  P4 Game ......... ______________   game.py, leaderboard.py, evaluate.py
  P5 Adaptive AI .. ______________   ai_opponent.py
  P6 Integration .. ______________   main.py, README.txt, requirements.txt
