"""Motor de render: fondos, bocadillos y salida a MP4 con ffmpeg."""
import math, random, subprocess, textwrap
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import chars as C
import audio as A

W, H, FPS = 1080, 1920, 30
FLOOR = 1560
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def kitchen():
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        k = y / H
        d.line([(0, y), (W, y)], fill=(int(255 - 20 * k), int(236 - 30 * k), int(190 - 30 * k)))
    # azulejos
    for y in range(820, 1180, 60):
        d.line([(0, y), (W, y)], fill=(240, 215, 170), width=3)
    for x in range(0, W, 60):
        d.line([(x, 820), (x, 1180)], fill=(240, 215, 170), width=3)
    # ventana
    C.RR(d, 90, 330, 470, 700, 20, (150, 215, 255), 10)
    C.E(d, 200, 470, 70, 35, "white", 0); C.E(d, 260, 450, 60, 40, "white", 0)
    d.line([(280, 330), (280, 700)], fill=C.OUT, width=8); d.line([(90, 515), (470, 515)], fill=C.OUT, width=8)
    # nevera
    C.RR(d, 760, 380, 1040, 1180, 30, (235, 245, 250), 8)
    d.line([(760, 640), (1040, 640)], fill=C.OUT, width=6)
    C.RR(d, 790, 520, 810, 600, 8, (150, 160, 170), 4); C.RR(d, 790, 680, 810, 800, 8, (150, 160, 170), 4)
    # encimera
    C.RR(d, -20, 1150, 720, 1200, 12, (120, 80, 50), 8)
    C.RR(d, 0, 1200, 700, 1420, 0, (200, 120, 70), 8)
    for x in (0, 233, 466):
        C.RR(d, x + 20, 1220, x + 213, 1400, 14, (215, 140, 85), 5)
        C.E(d, x + 116, 1250, 30, 8, (90, 60, 40), 3)
    # suelo de cuadros
    d.rectangle([0, 1420, W, H], fill=(250, 250, 250))
    for i, y in enumerate(range(1420, H, 90)):
        for j, x in enumerate(range(-90, W, 90)):
            if (i + j) % 2:
                d.rectangle([x, y, x + 90, y + 90], fill=(90, 160, 200))
    d.line([(0, 1420), (W, 1420)], fill=C.OUT, width=8)
    return im


def logo(d, x=W // 2, y=170, size=64):
    d.text((x, y), "MODO DESASTRE", font=C.font(size), fill=(255, 206, 40), anchor="mm",
           stroke_width=max(4, size // 9), stroke_fill=C.OUT)


def bubble(d, text, head_x, head_y, appear, who="bruno"):
    """Bocadillo con cola hacia la cabeza del personaje. appear: 0..1 animación de entrada."""
    if appear <= 0:
        return
    robot = who == "boto"
    fnt = ImageFont.truetype(MONO, 66) if robot else C.font(70)
    lines = textwrap.wrap(text, 17 if robot else 18)
    lh = 86
    tw = max(d.textlength(l, font=fnt) for l in lines)
    bw, bh = tw + 90, len(lines) * lh + 70
    s = 0.6 + 0.4 * ease(appear) + 0.06 * math.sin(min(1, appear) * math.pi)
    bw, bh = bw * s, bh * s
    cx = min(max(head_x, bw / 2 + 30), W - bw / 2 - 30)
    bottom = head_y - 190
    top = bottom - bh
    fill = (210, 250, 255) if robot else (255, 255, 255)
    d.polygon([(head_x - 30, bottom - 10), (head_x + 30, bottom - 10), (head_x + 5, head_y - 140)], fill=fill, outline=C.OUT)
    d.line([(head_x - 30, bottom), (head_x + 5, head_y - 140), (head_x + 30, bottom)], fill=C.OUT, width=7)
    d.rounded_rectangle([cx - bw / 2, top, cx + bw / 2, bottom], radius=45 * s, fill=fill, outline=C.OUT, width=7)
    d.polygon([(head_x - 26, bottom - 4), (head_x + 26, bottom - 4), (head_x + 5, head_y - 146)], fill=fill)
    name = {"bruno": ("BRUNO", (255, 120, 40)), "boto": ("B-0T0", (0, 170, 200)), "abuela": ("ABUELA ROSA", (150, 70, 200)), "profe": ("PROFE MARTA", (30, 150, 110))}[who]
    d.text((cx - bw / 2 + 30, top - 8), name[0], font=C.font(44), fill=name[1], anchor="ls", stroke_width=5, stroke_fill="white")
    if appear >= 0.5:
        y = top + 35 * s + lh * s / 2
        for l in lines:
            d.text((cx, y), l, font=fnt, fill=C.OUT, anchor="mm")
            y += lh * s


class Episode:
    """Línea de tiempo de 'beats'. Cada beat dibuja con draw(d, im, lt, beat)."""

    def __init__(self):
        self.beats = []
        self.events = []  # (tiempo, clip de audio)

    def add(self, dur, draw, audio=None, sfx=()):
        start = sum(b["d"] for b in self.beats)
        self.beats.append({"d": dur, "draw": draw, "start": start})
        if audio is not None:
            self.events.append((start + 0.25, audio))
        for at, name in sfx:
            self.events.append((start + at, A.sfx(name)))

    def line(self, who, text, draw, sfx=(), seed=0, spoken=None):
        clip = A.robot(text) if who == "boto" else A.voice(who, spoken or text)
        dur = max(2.2, len(clip) / A.SR + 0.8)
        self.add(dur, draw, clip, sfx)

    @property
    def length(self):
        return sum(b["d"] for b in self.beats)

    def render(self, out):
        total = self.length
        track = A.music(total) * 0.45
        for at, clip in self.events:
            A.mix(track, clip, at)
        wav = out.replace(".mp4", ".wav")
        A.write(track, wav)
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                              "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                              "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", out], stdin=subprocess.PIPE)
        n = int(total * FPS)
        bi = 0
        for f in range(n):
            t = f / FPS
            while bi < len(self.beats) - 1 and t >= self.beats[bi]["start"] + self.beats[bi]["d"]:
                bi += 1
            b = self.beats[bi]
            im = b["draw"](t - b["start"], t)
            p.stdin.write(im.tobytes())
        p.stdin.close()
        p.wait()
        return total
