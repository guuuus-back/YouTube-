"""Personajes de Modo Desastre: Bruno, B-0T0 y la abuela Rosa. Dibujo vectorial con PIL."""
import math
from PIL import ImageDraw, ImageFont

INTER_BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
INTER_BOLD = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
OUT = (35, 25, 45)  # contorno
_fonts = {}


def font(size, bold=False):
    key = (size, bold)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(INTER_BOLD if bold else INTER_BLACK, size)
    return _fonts[key]


def E(d, cx, cy, rx, ry, fill, w=6):
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=fill, outline=OUT, width=w)


def RR(d, x0, y0, x1, y1, r, fill, w=6):
    d.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=fill, outline=OUT, width=w)


def L(d, pts, w, fill=OUT):
    d.line(pts, fill=fill, width=w, joint="curve")
    for p in (pts[0], pts[-1]):
        d.ellipse([p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2], fill=fill)


def bruno(d, x, floor, t=0, k=1.0, mood="happy", talking=False, floury=False, pan=False, arms_up=False):
    """mood: happy, shock, annoyed, sad"""
    bob = math.sin(t * 6) * 6 * k
    skin = (245, 245, 245) if floury else (255, 205, 160)
    shirt = (235, 235, 235) if floury else (255, 120, 40)
    pants = (210, 210, 220) if floury else (40, 90, 200)
    hair = (225, 225, 225) if floury else (110, 60, 25)
    w = max(3, int(6 * k))
    # piernas
    for dx in (-40, 40):
        RR(d, x + (dx - 22) * k, floor - 150 * k, x + (dx + 22) * k, floor - 15 * k, 12 * k, pants, w)
        E(d, x + (dx + 8) * k, floor - 12 * k, 38 * k, 18 * k, (240, 240, 240) if floury else (230, 40, 60), w)
    # cuerpo
    by = floor - 150 * k + bob
    RR(d, x - 85 * k, by - 170 * k, x + 85 * k, by + 10 * k, 40 * k, shirt, w)
    # brazos
    for s in (-1, 1):
        sx, sy = x + s * 80 * k, by - 140 * k
        if arms_up:
            pts = [(sx, sy), (sx + s * 55 * k, sy - 70 * k), (sx + s * 70 * k, sy - 150 * k)]
        else:
            pts = [(sx, sy), (sx + s * 45 * k, sy + 60 * k), (sx + s * 50 * k, sy + 120 * k)]
        L(d, pts, int(30 * k), OUT)
        L(d, pts, int(20 * k), shirt)
        E(d, pts[-1][0], pts[-1][1], 20 * k, 20 * k, skin, w)
    # cabeza
    hy = by - 260 * k
    E(d, x, hy, 115 * k, 110 * k, skin, w)
    # pelo en pinchos
    spikes = []
    for i in range(6):
        a = math.pi + i * math.pi / 6
        spikes += [(x + math.cos(a) * 112 * k, hy + math.sin(a) * 105 * k - 10 * k),
                   (x + math.cos(a + math.pi / 12) * 150 * k, hy + math.sin(a + math.pi / 12) * 145 * k - 10 * k)]
    spikes += [(x + 112 * k, hy - 10 * k), (x - 112 * k, hy - 10 * k)]
    d.polygon(spikes, fill=hair, outline=OUT, width=w)
    # ojos
    for s in (-1, 1):
        ex = x + s * 42 * k
        if mood == "shock":
            E(d, ex, hy + 5 * k, 30 * k, 34 * k, "white", w)
            E(d, ex, hy + 5 * k, 9 * k, 9 * k, OUT, 1)
        elif mood == "annoyed":
            E(d, ex, hy + 10 * k, 24 * k, 22 * k, "white", w)
            d.rectangle([ex - 28 * k, hy - 16 * k, ex + 28 * k, hy + 6 * k], fill=skin)
            L(d, [(ex - 28 * k, hy + 6 * k), (ex + 28 * k, hy + 6 * k)], w)
            E(d, ex, hy + 18 * k, 9 * k, 9 * k, OUT, 1)
        else:
            E(d, ex, hy + 5 * k, 24 * k, 28 * k, "white", w)
            E(d, ex + 4 * k, hy + 10 * k, 12 * k, 14 * k, OUT, 1)
            E(d, ex + 7 * k, hy + 4 * k, 4 * k, 4 * k, "white", 0)
        # cejas
        tilt = {"annoyed": 14, "sad": -14, "shock": -4}.get(mood, 0) * k
        L(d, [(ex - 26 * k, hy - 40 * k - s * tilt), (ex + 26 * k, hy - 40 * k + s * tilt)], int(9 * k))
    # boca
    my = hy + 55 * k
    open_ = talking and (int(t * 9) % 2 == 0)
    if mood == "shock" or open_:
        E(d, x, my, 26 * k, (30 if mood == "shock" else 20) * k, (120, 20, 40), w)
    elif mood in ("annoyed", "sad"):
        d.arc([x - 30 * k, my, x + 30 * k, my + 30 * k], 200, 340, fill=OUT, width=w + 2)
    else:
        d.chord([x - 38 * k, my - 22 * k, x + 38 * k, my + 22 * k], 0, 180, fill=(120, 20, 40), outline=OUT, width=w)
    if pan:  # sartén en la cabeza
        E(d, x, hy - 95 * k, 125 * k, 40 * k, (70, 70, 80), w)
        RR(d, x + 110 * k, hy - 110 * k, x + 260 * k, hy - 85 * k, 10 * k, (60, 40, 30), w)
    return hy


def boto(d, x, floor, t=0, k=1.0, eyes="normal", talking=False, toast=False, arms_up=False, wig=False):
    """eyes: normal, x, happy, scan"""
    bob = math.sin(t * 5 + 1) * 5 * k
    metal, dark = (195, 205, 215), (120, 130, 145)
    w = max(3, int(6 * k))
    # ruedas
    for dx in (-70, 70):
        E(d, x + dx * k, floor - 35 * k, 38 * k, 38 * k, (50, 50, 60), w)
        E(d, x + dx * k, floor - 35 * k, 14 * k, 14 * k, dark, w)
    top = floor - 330 * k + bob
    # tostadas
    if toast:
        pop = min(1, (t % 0.6) / 0.15) if toast == "pop" else 1
        for dx in (-55, 55):
            RR(d, x + (dx - 40) * k, top - 70 * k * pop, x + (dx + 40) * k, top + 30 * k, 22 * k, (230, 160, 80), w)
    # cuerpo tostadora
    RR(d, x - 140 * k, top, x + 140 * k, floor - 60 * k, 45 * k, metal, w)
    for dx in (-55, 55):
        RR(d, x + (dx - 45) * k, top - 6 * k, x + (dx + 45) * k, top + 18 * k, 8 * k, OUT, 1)
    d.rounded_rectangle([x - 115 * k, top + 30 * k, x - 80 * k, floor - 90 * k], radius=12 * k, fill=(225, 232, 240))
    # palanca
    RR(d, x + 140 * k, top + 70 * k, x + 175 * k, top + 100 * k, 8 * k, (230, 60, 60), w)
    # antena
    L(d, [(x, top), (x, top - 70 * k)], int(8 * k))
    blink = (255, 60, 60) if int(t * 3) % 2 == 0 else (120, 20, 20)
    E(d, x, top - 80 * k, 16 * k, 16 * k, blink, w)
    if wig:  # peluca de Bruno
        hy = top + 20 * k
        spikes = []
        for i in range(6):
            a = math.pi + i * math.pi / 6
            spikes += [(x + math.cos(a) * 150 * k, hy + math.sin(a) * 90 * k),
                       (x + math.cos(a + math.pi / 12) * 190 * k, hy + math.sin(a + math.pi / 12) * 130 * k)]
        spikes += [(x + 150 * k, hy), (x - 150 * k, hy)]
        d.polygon(spikes, fill=(110, 60, 25), outline=OUT, width=w)
    # pantalla
    sx0, sy0, sx1, sy1 = x - 95 * k, top + 45 * k, x + 95 * k, top + 165 * k
    RR(d, sx0, sy0, sx1, sy1, 25 * k, (20, 30, 45), w)
    cyan = (60, 240, 255)
    for s in (-1, 1):
        ex, ey = x + s * 45 * k, top + 95 * k
        if eyes == "x":
            L(d, [(ex - 18 * k, ey - 18 * k), (ex + 18 * k, ey + 18 * k)], int(9 * k), (255, 70, 70))
            L(d, [(ex - 18 * k, ey + 18 * k), (ex + 18 * k, ey - 18 * k)], int(9 * k), (255, 70, 70))
        elif eyes == "happy":
            d.arc([ex - 22 * k, ey - 10 * k, ex + 22 * k, ey + 25 * k], 200, 340, fill=cyan, width=int(9 * k))
        elif eyes == "scan":
            off = math.sin(t * 10) * 15 * k
            d.rounded_rectangle([ex - 12 * k + off, ey - 20 * k, ex + 12 * k + off, ey + 20 * k], radius=6 * k, fill=cyan)
        else:
            d.rounded_rectangle([ex - 14 * k, ey - 22 * k, ex + 14 * k, ey + 22 * k], radius=7 * k, fill=cyan)
    # boca led
    my = top + 140 * k
    if talking:
        for i in range(7):
            h = (6 + abs(math.sin(t * 25 + i * 1.3)) * 14) * k
            d.rectangle([x + (-42 + i * 12) * k, my - h / 2, x + (-36 + i * 12) * k, my + h / 2], fill=cyan)
    else:
        d.rectangle([x - 40 * k, my - 3 * k, x + 40 * k, my + 3 * k], fill=cyan)
    # brazos
    for s in (-1, 1):
        sx, sy = x + s * 140 * k, top + 180 * k
        if arms_up:
            pts = [(sx, sy), (sx + s * 60 * k, sy - 60 * k), (sx + s * 70 * k, sy - 140 * k)]
        else:
            pts = [(sx, sy), (sx + s * 50 * k, sy + 40 * k), (sx + s * 55 * k, sy + 90 * k)]
        L(d, pts, int(14 * k), OUT)
        L(d, pts, int(8 * k), dark)
        d.arc([pts[-1][0] - 22 * k, pts[-1][1] - 5 * k, pts[-1][0] + 22 * k, pts[-1][1] + 35 * k], 180, 360, fill=OUT, width=int(9 * k))
    return top


def abuela(d, x, floor, t=0, k=1.0, mood="calm", talking=False, holding=False, dance=False,
           hair=(220, 220, 230), dress=(150, 70, 200), bun=True, glasses=(200, 160, 40)):
    """mood: calm, smug, stern"""
    bob = math.sin(t * 4 + 2) * 4 * k
    if dance:
        bob = -abs(math.sin(t * 7)) * 30 * k
        x = x + math.sin(t * 3.5) * 25 * k
    skin = (250, 210, 180)
    w = max(3, int(6 * k))
    for dx in (-30, 30):
        RR(d, x + (dx - 16) * k, floor - 90 * k, x + (dx + 16) * k, floor - 15 * k, 10 * k, skin, w)
        E(d, x + dx * k, floor - 12 * k, 32 * k, 15 * k, (90, 50, 30), w)
    by = floor - 80 * k + bob
    # vestido
    d.polygon([(x - 70 * k, by - 230 * k), (x + 70 * k, by - 230 * k), (x + 110 * k, by), (x - 110 * k, by)],
              fill=dress, outline=OUT, width=w)
    for i in range(3):
        E(d, x, by - (190 - i * 50) * k, 9 * k, 9 * k, (255, 220, 80), 2)
    for s in (-1, 1):
        sx, sy = x + s * 70 * k, by - 210 * k
        if dance:
            up = math.sin(t * 7 + (0 if s == 1 else math.pi)) > 0
            pts = [(sx, sy), (sx + s * 60 * k, sy - (60 if up else -20) * k), (sx + s * 70 * k, sy - (140 if up else -60) * k)]
        elif holding and s == -1:
            pts = [(sx, sy), (sx - 60 * k, sy + 40 * k), (sx - 90 * k, sy - 10 * k)]
        else:
            pts = [(sx, sy), (sx + s * 30 * k, sy + 70 * k), (sx + s * 30 * k, sy + 130 * k)]
        L(d, pts, int(28 * k), OUT)
        L(d, pts, int(18 * k), dress)
        E(d, pts[-1][0], pts[-1][1], 17 * k, 17 * k, skin, w)
    hy = by - 310 * k
    if bun:
        E(d, x, hy - 105 * k, 50 * k, 42 * k, hair, w)  # moño
    E(d, x, hy, 100 * k, 100 * k, skin, w)
    d.chord([x - 104 * k, hy - 104 * k, x + 104 * k, hy + 60 * k], 180, 360, fill=hair, outline=OUT, width=w)
    for s in (-1, 1):
        ex = x + s * 38 * k
        if mood == "smug":
            d.arc([ex - 18 * k, hy + 5 * k, ex + 18 * k, hy + 30 * k], 200, 340, fill=OUT, width=w + 2)
        elif mood == "stern":
            L(d, [(ex - 16 * k, hy + 18 * k), (ex + 16 * k, hy + 18 * k)], w + 2)
            L(d, [(ex - 22 * k, hy - 18 * k + s * 8 * k), (ex + 22 * k, hy - 18 * k - s * 8 * k)], int(8 * k))
        else:
            E(d, ex, hy + 18 * k, 8 * k, 10 * k, OUT, 1)
        d.ellipse([ex - 30 * k, hy - 10 * k, ex + 30 * k, hy + 45 * k], outline=glasses, width=int(7 * k))
    L(d, [(x - 8 * k, hy + 17 * k), (x + 8 * k, hy + 17 * k)], int(6 * k), glasses)
    my = hy + 65 * k
    if talking and int(t * 8) % 2 == 0:
        E(d, x, my, 20 * k, 14 * k, (120, 20, 40), w)
    elif mood == "stern":
        L(d, [(x - 22 * k, my), (x + 22 * k, my)], w + 1)
    else:
        d.arc([x - 28 * k, my - 18 * k, x + 28 * k, my + 12 * k], 20, 160, fill=OUT, width=w + 2)
    for s in (-1, 1):
        E(d, x + s * 65 * k, hy + 45 * k, 16 * k, 10 * k, (255, 150, 160), 0)
    return hy


def tortitas(d, x, y, k=1.0, n=6):
    w = max(3, int(6 * k))
    E(d, x, y + 10 * k, 120 * k, 28 * k, "white", w)
    for i in range(n):
        E(d, x, y - i * 28 * k, 95 * k, 26 * k, (225, 150, 70), w)
    d.polygon([(x - 60 * k, y - n * 28 * k + 8 * k), (x + 70 * k, y - n * 28 * k + 5 * k), (x + 75 * k, y - (n - 2) * 28 * k),
               (x + 40 * k, y - (n - 3) * 28 * k), (x - 20 * k, y - (n - 2) * 28 * k)], fill=(150, 70, 20))
    RR(d, x - 25 * k, y - n * 28 * k - 20 * k, x + 25 * k, y - n * 28 * k + 5 * k, 6 * k, (255, 230, 120), w)


def profe(d, x, floor, t=0, k=1.0, **kw):
    """La profe Marta: mismo cuerpo que la abuela, otros colores."""
    return abuela(d, x, floor, t, k, hair=(90, 45, 20), dress=(30, 150, 110), bun=False, glasses=(30, 30, 40), **kw)
