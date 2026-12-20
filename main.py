import os
import random
import time
import keyboard
import pyautogui
from PIL import Image

# --- CONFIGURATION ---
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0
SKIP_KEY = 'f8'
skip_requested = False
last_skip_time = 0.0

# Detect monitor resolution and select the matching assets folder
_, screen_height = pyautogui.size()
RESOLUTION = '1440p' if screen_height >= 1440 else '1080p'
IMAGE_DIR = os.path.join('assets', RESOLUTION)

# Load all images into memory once at startup
IMAGE_FILES = {
    'play': 'play.png',
    'found': 'found.png',
    'confirm': 'confirm.png',
    '1mana': '1mana.png',
    'endturn': 'endturn.png',
    'confirm_endturn': 'confirm_endturn.png',
    'settings': 'settings.png',
    'concede': 'concede.png',
    'defeat': 'defeat.png',
    'victory': 'victory.png',
}

IMAGES = {
    name: Image.open(os.path.join(IMAGE_DIR, path))
    for name, path in IMAGE_FILES.items()
}


def _on_skip_press(event):
    global skip_requested, last_skip_time
    now = time.time()
    # Only accept a skip if at least 0.5s has passed since the last one
    if now - last_skip_time > 0.5:
        skip_requested = True
        last_skip_time = now


keyboard.on_press_key(SKIP_KEY, _on_skip_press)


# --- UTILITY FUNCTIONS ---

def random_wait(min_val=0.1, max_val=0.5):
    """Waits for a random duration between min_val and max_val seconds."""
    time.sleep(random.uniform(min_val, max_val))


def check_skip(step_name, silent=False):
    global skip_requested
    if skip_requested:
        skip_requested = False
        if not silent:
            print(f"  [{SKIP_KEY.upper()} pressed, SKIPPING]")
        random_wait(0.2, 0.4)
        return True
    return False


def bezier_point(t, p0, p1, p2, p3):
    return (1 - t)**3 * p0 + 3 * (1 - t)**2 * t * p1 + 3 * (1 - t) * t**2 * p2 + t**3 * p3


def smooth_move(target_x, target_y, steps=None):
    start_x, start_y = pyautogui.position()
    if steps is None:
        steps = random.randint(25, 45)

    offset = random.randint(50, 150)
    ctrl1_x = start_x + (target_x - start_x) * random.uniform(0.2, 0.4) + random.randint(-offset, offset)
    ctrl1_y = start_y + (target_y - start_y) * random.uniform(0.2, 0.4) + random.randint(-offset, offset)
    ctrl2_x = start_x + (target_x - start_x) * random.uniform(0.6, 0.8) + random.randint(-offset, offset)
    ctrl2_y = start_y + (target_y - start_y) * random.uniform(0.6, 0.8) + random.randint(-offset, offset)

    for i in range(1, steps + 1):
        t_lin = i / steps
        t = t_lin * t_lin * (3 - 2 * t_lin)
        x = bezier_point(t, start_x, ctrl1_x, ctrl2_x, target_x)
        y = bezier_point(t, start_y, ctrl1_y, ctrl2_y, target_y)
        if i < steps:
            x += random.uniform(-1.5, 1.5)
            y += random.uniform(-1.5, 1.5)
        pyautogui.moveTo(x, y)
        time.sleep(random.uniform(0.005, 0.015))


def micro_adjust():
    """Small mouse adjustment right before clicking."""
    curr_x, curr_y = pyautogui.position()
    off_x = random.uniform(-2, 2)
    off_y = random.uniform(-2, 2)
    pyautogui.moveTo(curr_x + off_x, curr_y + off_y, duration=random.uniform(0.05, 0.15))


def move_to_left_side():
    width, height = pyautogui.size()
    target_x = random.randint(int(width * 0.02), int(width * 0.10))
    target_y = random.randint(int(height * 0.25), int(height * 0.75))
    smooth_move(target_x, target_y)


def random_screen_click():
    width, height = pyautogui.size()
    target_x = random.randint(int(width * 0.20), int(width * 0.80))
    target_y = random.randint(int(height * 0.20), int(height * 0.80))
    smooth_move(target_x, target_y)
    random_wait(0.05, 0.15)
    pyautogui.click()


def check_image(image_key, confidence=0.8):
    try:
        return pyautogui.locateOnScreen(IMAGES[image_key], confidence=confidence) is not None
    except pyautogui.ImageNotFoundException:
        return False


def check_match_end():
    """Returns True if either defeat.png or victory.png is visible."""
    return check_image('defeat') or check_image('victory')


def click_image(image_key, confidence=0.8, margin=5):
    try:
        box = pyautogui.locateOnScreen(IMAGES[image_key], confidence=confidence)
        if box is not None:
            rand_x = random.randint(box.left + margin, box.left + box.width - margin)
            rand_y = random.randint(box.top + margin, box.top + box.height - margin)
            smooth_move(rand_x, rand_y)
            micro_adjust()
            random_wait(0.05, 0.15)
            pyautogui.click()
            random_wait(0.2, 0.4)
            move_to_left_side()
            return True
    except pyautogui.ImageNotFoundException:
        pass
    return False


def wait_and_click(image_key, message, check_end=False):
    print(f"> {message}")
    while True:
        if check_skip(message):
            return 'skip'
        if check_end and check_match_end():
            return 'match_end'
        if click_image(image_key):
            return 'ok'
        random_wait(0.2, 0.5)


def wait_for_image(image_key, message=None, check_end=False, silent_skip=False):
    if message:
        print(f"> {message}")
    while True:
        if check_skip(message or image_key, silent=silent_skip):
            return 'skip'
        if check_end and check_match_end():
            return 'match_end'
        if check_image(image_key):
            return 'ok'
        random_wait(0.2, 0.5)


def wait_for_match_end(message="Waiting for match result..."):
    print(f"> {message}")
    while True:
        if check_skip(message):
            return 'skip'
        if check_match_end():
            return 'ok'
        random_wait(0.2, 0.5)


def verify_endturn(max_time=3.0):
    """Checks for confirm_endturn for a few seconds.
    Returns: 'ok' (confirmed), 'fail' (not found), 'match_end', or 'skip'."""
    start_time = time.time()
    while time.time() - start_time < max_time:
        if check_skip("Turn verification"):
            return 'skip'
        if check_match_end():
            return 'match_end'
        if check_image('confirm_endturn'):
            return 'ok'
        random_wait(0.2, 0.4)
    return 'fail'


def handle_match_end():
    print("> Match ended! Clicking through screens until Play appears...")
    while True:
        if check_skip("Post-match clicking"):
            return
        if check_image('play'):
            return
        random_screen_click()
        random_wait(1.5, 3.0)


# --- MAIN GAME LOOP ---

print(f"Ready! Loaded {RESOLUTION} assets. (Skip step: {SKIP_KEY.upper()} | Emergency stop: drag mouse to top-left corner)\n")

match_count = 1

while True:
    print(f"=== Match #{match_count} ===")

    # 1. Start / Play
    play_msg = "Go to the play tab..." if match_count == 1 else "Ready for the next game..."
    play_result = wait_and_click('play', play_msg)

    if play_result == 'ok':
        print("  Starting match search...")
        random_wait(0.5, 1.0)

        # 2. Wait for match found (only if Play wasn't skipped)
        if wait_for_image('found') == 'ok':
            print("  Match found!")
            random_wait(0.5, 1.0)

    # 3. Starting hand confirmation
    if wait_and_click('confirm', "Confirming starting hand...") == 'ok':
        print("  Hand confirmed!")
        random_wait(0.5, 1.0)

    # 4. Wait for Turn 1 (1 mana crystal)
    mana_result = wait_for_image('1mana', "Waiting for your first turn...", check_end=True)
    if mana_result == 'match_end':
        handle_match_end()
        match_count += 1
        continue

    # 5. End Turn Loop (5 confirmed turns)
    early_end = False
    successful_turns = 0
    while successful_turns < 5:
        result = wait_and_click(
            'endturn',
            f"Turn {successful_turns + 1}/5 - waiting for End Turn button...",
            check_end=True
        )

        if result == 'match_end':
            early_end = True
            break
        elif result == 'skip':
            successful_turns += 1
            continue
        elif result == 'ok':
            random_wait(1.0, 2.0)
            verification = verify_endturn(max_time=3.0)

            if verification == 'match_end':
                early_end = True
                break
            elif verification == 'ok':
                successful_turns += 1
                random_wait(1.0, 2.0)
            elif verification == 'skip':
                successful_turns += 1
            else:
                print(f"  Turn did not end, retrying turn {successful_turns + 1}/5...")
                random_wait(0.5, 1.0)

    if early_end:
        handle_match_end()
        match_count += 1
        continue

    # 6. Open Settings & Concede
    if wait_and_click('settings', "Opening menu...") == 'ok':
        random_wait(0.4, 0.8)

    if wait_and_click('concede', "Conceding match...") == 'ok':
        random_wait(0.5, 1.0)

    # 7. Wait for defeat/victory screen and return to lobby
    if wait_for_match_end() == 'ok':
        handle_match_end()

    print(f"Match #{match_count} complete!\n")
    match_count += 1
    random_wait(0.5, 1.5)
