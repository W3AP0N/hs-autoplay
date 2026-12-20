import time
import pyautogui

w, h = pyautogui.size()

print("1. Vidd az egeret a gomb BAL FELSŐ sarkára (3 mp)...")
time.sleep(3)
x1, y1 = pyautogui.position()

print("2. Vidd az egeret a gomb JOBB ALSÓ sarkára (3 mp)...")
time.sleep(3)
x2, y2 = pyautogui.position()

print(f"'box': ({x1/w:.4f}, {y1/h:.4f}, {x2/w:.4f}, {y2/h:.4f}),")
