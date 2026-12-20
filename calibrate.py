import time
import pyautogui

print("Vidd az egeret a pontra 3 másodpercen belül...")
time.sleep(3)

w, h = pyautogui.size()
x, y = pyautogui.position()
rgb = pyautogui.pixel(x, y)

print(f"'pos': ({x/w:.4f}, {y/h:.4f}),")
print(f"'rgb': {rgb},")
