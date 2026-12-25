# Hearthstone Quest Helper

> **Disclaimer:** This project is for educational purposes only. Its use may violate Blizzard's Terms of Service.

Built for those annoying "Play X games" quests. This script automatically plays them for you. It queues for a match, passes the turn 5 times, concedes, and starts over. It does not play any cards.

It works by checking pixel colors at specific points in the game window to detect the current state, then moving the cursor and clicking accordingly.

Works on both Windows and Linux, and adapts to any game window size.

## Packages

```bash
pip install pyautogui pynput pywinctl mss
pip install pywin32   # only on Windows
```

## Run

```bash
python main.py
```

Keep the game window visible. Do not cover or minimize it.

| Control                                     | Action            |
|---------------------------------------------|-------------------|
| F8                                          | Skip a step       |
| F9                                          | DEBUG mode on/off |
| Move mouse to top-left corner of the screen | Emergency stop    |

## Calibration

If the script fails to recognize a button, re-measure its values and update the `STATE_POINTS` dictionary in `main.py`. The DEBUG mode prints the detected colors.

| Script | Purpose |
|---|---|
| `calibrate.py` | Shows the `pos` and `rgb` values under the cursor |
| `box.py` | Measures a button's area (top-left, then bottom-right corner) |
| `jump.py` | Moves the cursor to `REL_X`, `REL_Y` and prints the color there |

**Important**: `calibrate.py` and `box.py` measure relative to the full screen, whereas `main.py` measures relative to the game window. Therefore, calibrate on a 16:9 primary monitor with the game in fullscreen.
