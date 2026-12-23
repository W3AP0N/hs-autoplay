import random
import time
from pynput import keyboard as pynput_kb
import pyautogui
import pywinctl as pwc
import mss
import platform
import ctypes

IS_WINDOWS = platform.system() == "Windows"

if IS_WINDOWS:
    import win32gui
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        pass

# --- CONFIGURATION ---
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0
SKIP_KEY = pynput_kb.Key.f8
DEBUG_KEY = pynput_kb.Key.f9
DEBUG = False
_debug_cache = {}
skip_requested = False
last_skip_time = 0.0
sct = mss.MSS()
_win = None

# State definitions using relative coordinates (0.0 - 1.0) inside a 16:9 game box.
# IMPORTANT: Replace these placeholder 'pos' and 'rgb' values with your own measured values!
STATE_POINTS = {
    'play': {
        'pos': (0.7285, 0.7785),
        'rgb': (92, 255, 255),
        'box': (0.7008, 0.7708, 0.7621, 0.8757),
        'tol': 45,
    },
    'found': {
        'pos': (0.5148, 0.8361),
        'rgb': (62, 61, 56),
        'tol': 18,
    },
    'search_stopped': {
        'pos': (0.5148, 0.8361),
        'rgb': (74, 21, 19),
        'tol': 20,
    },
    'search_restarted': {
        'pos': (0.5145, 0.8333),
        'rgb': (241, 206, 179),
        'tol': 25,
    },
    'confirm': {
        'pos': (0.4941, 0.7632),
        'rgb': (180, 232, 255),
        'box': (0.4664, 0.7646, 0.5367, 0.7944),
        'tol': 25,
    },
    '1mana': {
        'pos': (0.6918, 0.9181),
        'rgbs': [
            (39, 70, 105),
            (48, 82, 121),
        ],
        'tol': 45,
    },
    'endturn': {
        'pos': (0.8082, 0.4340),
        'rgbs': [
            (242, 193, 123),
            (168, 145, 129),
            (241, 209, 181),
            (160, 199, 172),
            (255, 255, 183),
        ],
        'box': (0.7836, 0.4285, 0.8434, 0.4667),
        'tol': 45,
    },
    'confirm_endturn': {
        'pos': (0.8145, 0.4389),
        'rgb': (78, 64, 53),
        'tol': 40,
    },
    'settings': {
        'box': (0.9668, 0.9618, 0.9871, 0.9847),
        'anchor': 'bottom_right',
    },
    'concede': {
        'box': (0.4551, 0.3333, 0.5453, 0.3590),
    },
    'match_end_text': {
        'positions': [
            (0.4219, 0.9340),
            (0.4293, 0.9368),
            (0.4734, 0.9424),
            (0.5293, 0.9444),
            (0.5785, 0.9521),
        ],
        'rgb': (255, 255, 255),
        'tol': 20,
    },
}


def _on_skip_press(key):
    global skip_requested, last_skip_time, DEBUG
    now = time.time()
    if key == SKIP_KEY and now - last_skip_time > 0.5:
        skip_requested = True
        last_skip_time = now
    elif key == DEBUG_KEY:
        DEBUG = not DEBUG
        _debug_cache.clear()
        print(f"\n  [DEBUG MODE: {'ON' if DEBUG else 'OFF'}]\n")

_listener = pynput_kb.Listener(on_press=_on_skip_press)
_listener.daemon = True
_listener.start()

def debug_log(key, value, message):
    """Csak akkor írja ki az üzenetet, ha DEBUG aktív ÉS megváltozott az érték."""
    if not DEBUG:
        return
    if _debug_cache.get(key) != value:
        _debug_cache[key] = value
        print(f"  [DBG] {message}")

# --- COORDINATE & COLOR FUNCTIONS ---

GAME_WINDOW_TITLE = "Hearthstone"

def get_game_rect():
    """Windows-on pontos belső kliensterület (win32gui), Linuxon pywinctl."""
    global _win
    while True:
        try:
            if IS_WINDOWS:
                hwnd = win32gui.FindWindow(None, GAME_WINDOW_TITLE)
                if hwnd and win32gui.IsWindowVisible(hwnd) and not win32gui.IsIconic(hwnd):
                    left, top, right, bottom = win32gui.GetClientRect(hwnd)
                    screen_left, screen_top = win32gui.ClientToScreen(hwnd, (left, top))
                    w, h = right - left, bottom - top
                    if w > 0 and h > 0:
                        return (screen_left, screen_top, w, h)
            else:
                if _win is None or not _win.isAlive:
                    wins = pwc.getWindowsWithTitle(GAME_WINDOW_TITLE)
                    _win = wins[0] if wins else None
                if _win and not _win.isMinimized and _win.width > 0 and _win.height > 0:
                    return (_win.left, _win.top, _win.width, _win.height)
        except Exception:
            _win = None
        time.sleep(0.5)


def rel_to_screen(rel_x, rel_y, anchor='center', base_aspect=16/9, rect=None):
    """Hearthstone (Unity) skálázás: mindig a magassághoz (h) igazodik."""
    left, top, w, h = rect or get_game_rect()
    eff_w = h * base_aspect

    if anchor == 'bottom_right':
        off_x = left + (w - eff_w)
    else:
        off_x = left + (w - eff_w) / 2

    return int(off_x + eff_w * rel_x), int(top + h * rel_y)


_offscreen_warned = False

def get_pixels(points):
    """Több pont RGB színét olvassa ki egyetlen mss képernyőfotóból."""
    global _offscreen_warned
    rect = get_game_rect()
    coords = [rel_to_screen(*p, rect=rect) for p in points]
    sw, sh = pyautogui.size()

    if any(x < 0 or y < 0 or x >= sw or y >= sh for x, y in coords):
        if not _offscreen_warned:
            print("  [!] Hearthstone window is off-screen! - Waiting...")
            _offscreen_warned = True
        return [None] * len(coords)

    if _offscreen_warned:
        print("  [OK] Window is back on screen, resuming...")
        _offscreen_warned = False

    xs, ys = zip(*coords)
    left, top = min(xs), min(ys)
    shot = sct.grab({
        "left": left,
        "top": top,
        "width": max(xs) - left + 1,
        "height": max(ys) - top + 1,
    })
    return [shot.pixel(x - left, y - top) for x, y in coords]


def get_pixel_color(rel_x, rel_y):
    """Returns the RGB tuple of the pixel, or None if outside the screen."""
    return get_pixels([(rel_x, rel_y)])[0]


def color_matches(actual_rgb, target_rgb, tolerance=35):
    """Returns True if actual_rgb is within tolerance of target_rgb."""
    return all(abs(a - t) <= tolerance for a, t in zip(actual_rgb, target_rgb))


def check_state(state_key):
    """Returns True if the pixel color(s) for state_key match the target."""
    cfg = STATE_POINTS[state_key]
    tol = cfg['tol']

    if 'positions' in cfg:
        colors = get_pixels(cfg['positions'])
        if any(c is None for c in colors):
            if DEBUG:
                debug_log(state_key, None, f"{state_key}: off-screen")
            return False
        matches = sum(color_matches(c, cfg['rgb'], tol) for c in colors)
        matched = matches >= 4
        return matched

    actual = get_pixel_color(*cfg['pos'])
    if actual is None:
        if DEBUG:
            debug_log(state_key, None, f"{state_key}: off-screen")
        return False

    if 'rgbs' in cfg:
        matched = any(color_matches(actual, target, tol) for target in cfg['rgbs'])
    else:
        matched = color_matches(actual, cfg['rgb'], tol)

    if DEBUG:
        debug_log(
            state_key,
            (matched, actual),
            f"{state_key}: {matched} | látott={actual} (tol={tol})"
        )
    return matched


def check_endturn_safe():
    if not check_state('endturn'):
        return False

    x1, y1, x2, y2 = STATE_POINTS['endturn']['box']
    px1, py1 = rel_to_screen(x1, y1)
    px2, py2 = rel_to_screen(x2, y2)

    shot = sct.grab({
        "left": px1,
        "top": py1,
        "width": max(1, px2 - px1),
        "height": max(1, py2 - py1),
    })
    rgb = shot.rgb
    pixels = zip(rgb[0::3], rgb[1::3], rgb[2::3])
    dark = sum(max(p) < 60 for p in pixels)
    dark_ratio = dark / (len(rgb) // 3)
    is_safe = dark_ratio > 0.05

    if DEBUG:
        # 2 tizedesre kerekítve hasonlítjuk, hogy minimális zajra ne spameljen
        rounded = round(dark_ratio, 2)
        debug_log(
            'endturn_safe',
            (is_safe, rounded),
            f"endturn_safe: {is_safe} | dark_ratio={dark_ratio:.3f}"
        )
    return is_safe

def check_match_end():
    """Returns True if the 'Click to continue' text is detected."""
    return check_state('match_end_text')


# --- UTILITY FUNCTIONS ---

def random_wait(min_val=0.1, max_val=0.5):
    """Waits for a random duration between min_val and max_val seconds."""
    time.sleep(random.uniform(min_val, max_val))


def check_skip(step_name, silent=False):
    global skip_requested
    if skip_requested:
        skip_requested = False
        if not silent:
            print(f"  [{SKIP_KEY.name.upper()} pressed, SKIPPING]")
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
    target_x, target_y = rel_to_screen(random.uniform(0.02, 0.10), random.uniform(0.25, 0.75))
    smooth_move(target_x, target_y)


def random_screen_click():
    target_x, target_y = rel_to_screen(random.uniform(0.20, 0.80), random.uniform(0.20, 0.80))
    smooth_move(target_x, target_y)
    random_wait(0.05, 0.15)
    pyautogui.click()


def click_state(state_key):
    """Clicks at a random point inside the button's relative bounding box."""
    cfg = STATE_POINTS[state_key]
    anchor = cfg.get('anchor', 'center')

    if 'box' in cfg:
        x1, y1, x2, y2 = cfg['box']
        rel_x = random.uniform(x1, x2)
        rel_y = random.uniform(y1, y2)
    else:
        rel_x, rel_y = cfg['pos']

    tx, ty = rel_to_screen(rel_x, rel_y, anchor=anchor)
    smooth_move(tx, ty)
    micro_adjust()
    random_wait(0.05, 0.15)
    pyautogui.click()
    random_wait(0.2, 0.4)
    move_to_left_side()


def wait_and_click(state_key, message, check_end=False, confirm_duration=0.0):
    print(f"> {message}")
    match_start = None
    while True:
        if check_skip(message):
            return 'skip'
        if check_end and check_match_end():
            return 'match_end'

        found = check_endturn_safe() if state_key == 'endturn' else check_state(state_key)

        if found:
            if confirm_duration <= 0:
                click_state(state_key)
                return 'ok'
            if match_start is None:
                match_start = time.time()
            elif time.time() - match_start >= confirm_duration:
                click_state(state_key)
                return 'ok'
        else:
            match_start = None

        random_wait(0.15, 0.25)


def wait_for_state(state_key, message=None, check_end=False):
    if message:
        print(f"> {message}")
    while True:
        if check_skip(message or state_key):
            return 'skip'
        if check_end and check_match_end():
            return 'match_end'
        if check_state(state_key):
            return 'ok'
        random_wait(0.2, 0.5)


def wait_for_match_found():
    """Waits for match found. If search is stopped, waits until manually restarted."""
    while True:
        if check_skip("Match search"):
            return 'skip'

        if check_state('found') or check_state('confirm'):
            return 'ok'

        if check_state('search_stopped'):
            print("  [!] Search was stopped! Please restart the search manually...")
            while True:
                if check_skip("Waiting for manual search restart"):
                    return 'skip'
                if check_state('search_restarted'):
                    print("  Starting match search...")
                    random_wait(0.5, 1.0)
                    break
                random_wait(0.2, 0.5)

        random_wait(0.2, 0.5)


def concede():
    """Újrapróbálja a feladást, amíg meg nem jelenik a meccs vége vagy a Play gomb."""
    print("> Conceding match...")
    while not check_match_end():
        if check_state('play'):
            return True
        if check_skip("Concede"):
            return False
        click_state('settings')
        random_wait(0.4, 0.8)
        click_state('concede')
        deadline = time.time() + 15
        while time.time() < deadline and not check_match_end() and not check_state('play'):
            if check_skip("Waiting for match result"):
                return False
            time.sleep(0.2)
    return True


def verify_endturn(max_time=3.0):
    """Checks for confirm_endturn color for a few seconds.
    Returns: 'ok' (confirmed), 'fail' (not found), 'match_end', or 'skip'."""
    start_time = time.time()
    while time.time() - start_time < max_time:
        if check_skip("Turn verification"):
            return 'skip'
        if check_match_end():
            return 'match_end'
        if check_state('confirm_endturn'):
            return 'ok'
        random_wait(0.2, 0.4)

    return 'fail'


def handle_match_end():
    print("> Match ended! Clicking through screens until Play appears...")
    while True:
        if check_skip("Post-match clicking"):
            return
        if check_state('play'):
            return
        random_screen_click()
        random_wait(1.5, 3.0)

def play_match(match_count):
    """Lejátszik egy meccset. True, ha jöhetnek a meccs végi képernyők."""
    msg = "Go to the play tab..." if match_count == 1 else "Ready for the next game..."
    if wait_and_click('play', msg) == 'ok':
        print("  Starting match search...")
        random_wait(0.5, 1.0)
        if wait_for_match_found() == 'ok':
            print("  Match found!")
            random_wait(0.5, 1.0)

    result = wait_and_click(
        'confirm', "Confirming starting hand...",
        check_end=True, confirm_duration=0.8
    )
    if result == 'match_end':
        return True
    if result == 'ok':
        print("  Hand confirmed!")
        random_wait(0.5, 1.0)

    if wait_for_state('1mana', "Waiting for your first turn...", check_end=True) == 'match_end':
        return True

    turns = 0
    while turns < 5:
        result = wait_and_click(
            'endturn', f"Turn {turns + 1}/5 - waiting for End Turn button...",
            check_end=True
        )
        if result == 'ok':
            random_wait(1.0, 1.5)
            result = verify_endturn()
            if result == 'fail':
                print(f"  Turn did not end, retrying turn {turns + 1}/5...")
                random_wait(0.5, 1.0)
                continue
            if result == 'ok':
                random_wait(1.5, 2.5)
        if result == 'match_end':
            return True
        turns += 1

    return concede()


# --- MAIN GAME LOOP ---
print(f"Ready! (Skip: {SKIP_KEY.name.upper()} | Debug: {DEBUG_KEY.name.upper()} | Emergency stop: top-left corner)\n")

match_count = 1
while True:
    print(f"=== Match #{match_count} ===")
    if play_match(match_count):
        handle_match_end()
    print(f"Match #{match_count} complete!\n")
    match_count += 1
    random_wait(0.5, 1.5)
