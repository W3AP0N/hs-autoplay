import time
import pyautogui

w, h = pyautogui.size()

print("1. Move the mouse to the TOP LEFT corner of the button (3 sec)...")
time.sleep(3)
x1, y1 = pyautogui.position()

print("2. Move the mouse to the BOTTOM RIGHT corner of the button (3 sec)...")
time.sleep(3)
x2, y2 = pyautogui.position()

print(f"'box': ({x1/w:.4f}, {y1/h:.4f}, {x2/w:.4f}, {y2/h:.4f}),")
