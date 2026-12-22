import time
import pyautogui

print("Move the mouse to the point within 3 seconds...")
time.sleep(3)

w, h = pyautogui.size()
x, y = pyautogui.position()
rgb = pyautogui.pixel(x, y)

print(f"'pos': ({x/w:.4f}, {y/h:.4f}),")
print(f"'rgb': {rgb},")
