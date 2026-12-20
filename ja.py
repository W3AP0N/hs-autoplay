import pyautogui

def check_endturn_safe():
    # 1. Először a már meglévő sárga gomb színellenőrzés
    if not check_state('endturn'):
        return False

    # 2. Készítünk egy PICI screenshotot csak a gomb dobozáról
    x1, y1, x2, y2 = STATE_POINTS['endturn']['box']
    px1, py1 = rel_to_screen(x1, y1)
    px2, py2 = rel_to_screen(x2, y2)

    region = (px1, py1, max(1, px2 - px1), max(1, py2 - py1))
    btn_img = pyautogui.screenshot(region=region)

    # Megszámoljuk, hogy a pixelek hány százaléka sötét/fekete (az "END TURN" betűi)
    pixels = list(btn_img.getdata())
    dark_count = sum(1 for r, g, b in pixels if r < 60 and g < 60 and b < 60)
    dark_ratio = dark_count / len(pixels)

    # Ha legalább a gomb 5%-a koromfekete (a rewind homokja kivilágosítja ezeket!)
    return dark_ratio > 0.05