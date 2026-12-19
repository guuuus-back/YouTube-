"""Kit para escribir episodios rápido: fondos, reparto, gancho, rebobinado y final con like."""
import math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import chars as C
import audio as A
from engine import Episode, kitchen, bubble, logo, ease, W, H, FLOOR, MONO

DRAW = {"bruno": C.bruno, "boto": C.boto, "abuela": C.abuela, "profe": C.profe}
FLOOR_OFF = {"bruno": 20, "boto": 0, "abuela": 10, "profe": 10}
HEAD_OFF = {"bruno": -100, "boto": -30, "abuela": -100, "profe": -100}
NAMES = {"profe": ("PROFE MARTA", (30, 150, 110))}


def classroom():
    im = Image.new("RGB", (W, H), (200, 230, 215))
    d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / H
        d.line([(0, y), (W, y)], fill=(int(215 - 25 * k), int(235 - 25 * k), int(220 - 25 * k)))
    C.RR(d, 60, 320, 1020, 800, 16, (40, 90, 60), 12)  # pizarra
    d.rectangle([60, 800, 1020, 830], fill=(150, 100, 60), outline=C.OUT, width=6)
    d.text((540, 450), "7 x 8 = ?", font=C.font(110), fill="white", anchor="mm")
    d.text((540, 620), "EXAMEN HOY", font=C.font(80), fill=(255, 230, 120), anchor="mm")
    for x in (120, 900):
        C.E(d, x, 960, 60, 60, "white", 8)
        d.line([(x, 960), (x, 920)], fill=C.OUT, width=6); d.line([(x, 960), (x + 30, 960)], fill=C.OUT, width=6)
    d.rectangle([0, 1420, W, H], fill=(205, 160, 110))
    for y in range(1420, H, 70):
        d.line([(0, y), (W, y)], fill=(180, 135, 90), width=5)
    d.line([(0, 1420), (W, 1420)], fill=C.OUT, width=8)
    return im


def livingroom():
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / H
        d.line([(0, y), (W, y)], fill=(int(190 - 30 * k), int(215 - 30 * k), int(255 - 40 * k)))
    for x in range(0, W, 120):  # papel pintado
        for y in range(300, 1300, 120):
            d.ellipse([x + 50, y + 50, x + 70, y + 70], fill=(170, 200, 250))
    C.RR(d, 80, 380, 420, 620, 12, (250, 230, 160), 8)  # cuadro
    d.polygon([(130, 590), (230, 450), (300, 540), (350, 480), (390, 590)], fill=(90, 170, 90))
    C.E(d, 330, 440, 30, 30, (255, 200, 40), 0)
    C.RR(d, 620, 480, 1010, 760, 16, (30, 30, 40), 10)  # tele
    C.RR(d, 650, 510, 980, 730, 6, (70, 120, 190), 0)
    d.rectangle([790, 760, 840, 830], fill=C.OUT)
    C.RR(d, 0, 1080, 1080, 1180, 40, (230, 80, 90), 8)  # sofá
    C.RR(d, -40, 1150, 1120, 1330, 30, (240, 100, 110), 8)
    d.rectangle([0, 1420, W, H], fill=(140, 90, 60))
    for y in range(1420, H, 80):
        d.line([(0, y), (W, y)], fill=(120, 75, 50), width=5)
    C.RR(d, 140, 1500, 940, 1860, 60, (250, 210, 90), 0)  # alfombra
    d.line([(0, 1420), (W, 1420)], fill=C.OUT, width=8)
    return im


BGS = {"kitchen": kitchen(), "classroom": classroom(), "living": livingroom()}


def banner(d, text, color=(230, 30, 40)):
    f = C.font(66)
    tw = d.textlength(text, font=f)
    d.rounded_rectangle([W / 2 - tw / 2 - 45, 250, W / 2 + tw / 2 + 45, 390], radius=30, fill=color, outline="white", width=8)
    d.text((W / 2, 320), text, font=f, fill="white", anchor="mm")


def thumbs_up(d, cx, cy, s=1.0):
    C.E(d, cx, cy, 110 * s, 110 * s, (40, 120, 255), int(8 * s))
    C.RR(d, cx - 55 * s, cy - 15 * s, cx + 45 * s, cy + 60 * s, 18 * s, "white", int(6 * s))
    C.RR(d, cx - 80 * s, cy - 10 * s, cx - 55 * s, cy + 60 * s, 6 * s, "white", int(6 * s))
    d.polygon([(cx - 40 * s, cy - 15 * s), (cx - 10 * s, cy - 80 * s), (cx + 15 * s, cy - 70 * s), (cx + 5 * s, cy - 15 * s)],
              fill="white", outline=C.OUT, width=int(6 * s))


def cta_buttons(d, lt, gt):
    if lt <= 0:
        return
    p = ease(lt / 0.35)
    s = p * (1 + 0.07 * math.sin(gt * 9))
    thumbs_up(d, 250, 330, s * 0.85)
    bw, bh = 300 * s, 68 * s
    d.rounded_rectangle([700 - bw, 330 - bh, 700 + bw, 330 + bh], radius=45, fill=(230, 30, 40), outline="white", width=9)
    if p > 0.5:
        d.text((700, 330), "SUSCRÍBETE", font=C.font(int(70 * s) + 1), fill="white", anchor="mm")


def scene(gt, bg, cast, say=None, lt=0, props=None, over=None, banner_text=None, cta=None):
    """cast: lista de (personaje, x, {opciones}). props/over: funciones (d, lt, gt) que dibujan detrás/delante."""
    im = BGS[bg].copy()
    d = ImageDraw.Draw(im)
    if props:
        props(d, lt, gt)
    heads = {}
    for who, x, kw in cast:
        kw = dict(kw)
        if say and say[0] == who:
            kw.setdefault("talking", True)
        y = DRAW[who](d, x, FLOOR + FLOOR_OFF[who], gt, **kw)
        heads[who] = (x, y + HEAD_OFF[who])
    if over:
        over(d, lt, gt)
    logo(d)
    if banner_text:
        banner(d, banner_text)
    if cta is not None:
        cta_buttons(d, lt - cta, gt)
    if say:
        who, text = say
        hx, hy = heads[who]
        bubble_named(d, text, hx, hy, lt / 0.25, who)
    return im


def bubble_named(d, text, hx, hy, appear, who):
    bubble(d, text, hx, hy, appear, who)


def rewind(base_im, label):
    def draw(lt, gt):
        im = base_im.convert("L").convert("RGB")
        d = ImageDraw.Draw(im)
        off = int(lt * 900) % 60
        for y in range(-60 + off, H, 60):
            d.rectangle([0, y, W, y + 12], fill="white")
        d.text((W / 2, 900), "◀◀", font=ImageFont.truetype(MONO, 200), fill="white", anchor="mm", stroke_width=10, stroke_fill=C.OUT)
        d.text((W / 2, 1080), label, font=C.font(78), fill=(255, 206, 40), anchor="mm", stroke_width=10, stroke_fill=C.OUT)
        return im
    return draw


class Story:
    """Atajos para escribir un episodio línea a línea."""

    def __init__(self):
        self.ep = Episode()

    def line(self, who, text, bg, cast, spoken=None, sfx=(), **kw):
        draw = lambda lt, gt: scene(gt, bg, cast, say=(who, text), lt=lt, **kw)
        voice = "abuela" if who == "profe" else who
        self.ep.line(voice, text, draw, sfx=sfx, spoken=spoken)
        if who == "profe":  # la profe: voz algo más aguda que la abuela
            at, _ = self.ep.events[-1]
            self.ep.events[-1] = (at, A.voice("profe", spoken or text))

    def action(self, dur, draw, sfx=(), audio=None):
        self.ep.add(dur, draw, audio, sfx)

    def hook(self, who, text, bg, cast, banner_text, spoken=None, sfx=(), **kw):
        """Gancho: arranca a los 0,1 s con frase + cartel, sin esperas."""
        clip = A.robot(spoken or text) if who == "boto" else A.voice("abuela" if who == "profe" else who, spoken or text)
        dur = len(clip) / A.SR + 0.5
        draw = lambda lt, gt: scene(gt, bg, cast, say=(who, text), lt=lt + 0.25, banner_text=banner_text, **kw)
        self.ep.add(dur, draw, sfx=sfx)
        self.ep.events.append((0.1, clip))

    def rewind(self, label, bg, cast, **kw):
        base = scene(0, bg, cast, **kw)
        self.ep.add(0.9, rewind(base, label))
        self.ep.events.append((self.ep.beats[-1]["start"], A.rewind()))
