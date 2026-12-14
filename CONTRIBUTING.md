# How to submit your work

One repo for the whole team. Each person works on **their own branch** and
sends their work with a **pull request** (PR). Nobody pushes straight to `main`.

## Your branch

| Role | Branch | Your files |
|------|--------|------------|
| P1 Model | `p1-model` | train_model.py, model.py, models/rps_model.h5, graphs/ |
| P2 Webcam | `p2-webcam` | camera.py, collect_photos.py |
| P3 Overlay | `p3-overlay` | overlay.py |
| P4 Game | `p4-game` | game.py, leaderboard.py, evaluate.py |
| P5 Adaptive AI | `p5-ai` | ai_opponent.py |
| P6 Integration | `p6-integration` | main.py, README.txt, requirements.txt |
| Everyone (photos) | `photos-<yourname>` | data/webcam/rock, paper, scissors |

**Only edit your own files.** `config.py` is shared: change it only after
telling the group, in its own small PR.

## First time

```
git clone <repo URL>
cd RPS_Arena
pip install -r requirements.txt
git checkout p1-model        # use YOUR branch
```

## Every day (push every day, even if it isn't finished)

```
git pull origin main         # get everyone else's latest work
# ... work on your files ...
git add <your files>
git commit -m "P1: added augmentation"
git push
```

## When a piece works: open a pull request

1. On GitHub: **Pull requests -> New pull request**, base `main`, compare `<your branch>`.
2. Write what it does and how you tested it (`python yourfile.py`).
3. P6 (or anyone else) checks it and clicks **Merge**.

## Rules (from the plan, section 2.4)

- Code from the internet gets a comment with its URL above it:
  `# Adapted from: https://...`
- Every function has a short comment or docstring.
- Every file runs alone: `if __name__ == "__main__":` at the bottom.
- Don't rename a function or change what it returns (the contract in section 2.2)
  without telling everyone.

## Stand-ins

Every file already has a simple **stand-in** version that follows the function
contract, so `python main.py` runs from day 1 (keyboard text game).
Replace the stand-in in your file with the real thing. The rest of the team
keeps working while you do.
