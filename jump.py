import time
import mss
import pyautogui

REL_X, REL_Y = 0.7285, 0.7785

def rel_to_screen(rel_x, rel_y, base_aspect=16/9):
    w, h = pyautogui.size()

    if (w / h) > base_aspect:
        eff_w = h * base_aspect
        eff_h = h
        off_x = (w - eff_w) / 2
        off_y = 0
    else:
        eff_w = w
        eff_h = w / base_aspect
        off_x = 0
        off_y = (h - eff_h) / 2

    return int(off_x + eff_w * rel_x), int(off_y + eff_h * rel_y)

print("Moving cursor in 3 seconds...")
time.sleep(3)

x, y = rel_to_screen(REL_X, REL_Y)
pyautogui.moveTo(x, y, duration=0.3)

# Rövid várakozás, ha az egér ráhúzásától (hover) változik a gomb fénye
time.sleep(0.2)

with mss.mss() as sct:
    rgb = sct.grab({"left": x, "top": y, "width": 1, "height": 1}).pixel(0, 0)

print(f"Screen coordinates: ({x}, {y})")
print(f"'rgb': {rgb},")
