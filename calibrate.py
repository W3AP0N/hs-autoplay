import time
import mss
import pyautogui

print("Move the mouse to the point within 3 seconds...")
time.sleep(3)

w, h = pyautogui.size()
x, y = pyautogui.position()

with mss.MSS() as sct:
    rgb = sct.grab({"left": x, "top": y, "width": 1, "height": 1}).pixel(0, 0)

print(f"'pos': ({x/w:.4f}, {y/h:.4f}),")
print(f"'rgb': {rgb},")
