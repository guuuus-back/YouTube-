"""Episodio 1: Cocinando sin mamá."""
import math, random, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import chars as C
from engine import MONO as MONO_F, Episode, kitchen, bubble, logo, ease, W, H, FLOOR

BG = kitchen()
BX, TX, AX = 240, 640, 880  # posiciones de Bruno, B-0T0 y la abuela
random.seed(7)
SPLATS = [(random.randint(60, 1020), random.randint(1600, 1880), random.randint(40, 80)) for _ in range(9)]
DUST = [(random.uniform(0, 2 * math.pi), random.uniform(0.4, 1)) for _ in range(40)]


def counter(d, flour=True, eggs=True, mess=False):
    C.E(d, 470, 1110, 90, 45, (240, 240, 250))  # bol
    d.chord([380, 1060, 560, 1160], 0, 180, fill=(120, 190, 255), outline=C.OUT, width=6)
    if eggs:
        for i in range(3):
            C.E(d, 120 + i * 55, 1120, 24, 30, (255, 250, 235))
    if flour:
        C.RR(d, 600, 980, 720, 1150, 14, (220, 190, 140))
        d.text((660, 1070), "HARINA", font=C.font(26), fill=C.OUT, anchor="mm")


def mess(d, keep=1.0):
    n = int(len(SPLATS) * keep + 0.999)
    for x, y, r in SPLATS[:n]:
        d.polygon([(x + math.cos(a) * r * (1 + 0.35 * math.sin(a * 5)), y + math.sin(a) * r * 0.45 * (1 + 0.35 * math.sin(a * 5)))
                   for a in [i * math.pi / 12 for i in range(24)]], fill=(255, 255, 255), outline=C.OUT, width=4)
        C.E(d, x, y, r * 0.35, r * 0.2, (255, 190, 30), 3)


def scene(gt, b=None, t=None, a=None, ax=AX, tx=TX, props=None, say=None, lt=0):
    im = BG.copy()
    d = ImageDraw.Draw(im)
    logo(d)
    if props:
        props(d)
    heads = {}
    if t is not None:
        heads["boto"] = (tx, C.boto(d, tx, FLOOR, gt, **t) - 30)
    if b is not None:
        heads["bruno"] = (BX, C.bruno(d, BX, FLOOR + 20, gt, **b) - 100)
    if a is not None:
        heads["abuela"] = (ax, C.abuela(d, ax, FLOOR + 10, gt, **a) - 100)
    if say:
        who, text = say
        hx, hy = heads[who]
        bubble(d, text, hx, hy, lt / 0.25, who)
    return im


def title(lt, gt):
    im = scene(gt, b={"mood": "happy"}, t={"eyes": "happy"}, props=counter).filter(ImageFilter.GaussianBlur(8))
    d = ImageDraw.Draw(im)
    s = ease(lt / 0.4)
    wob = math.sin(gt * 8) * 4
    for i, word in enumerate(("MODO", "DESASTRE")):
        d.text((W / 2 + wob, 720 + i * 190), word, font=C.font(int(190 * s) + 1), fill=(255, 206, 40), anchor="mm",
               stroke_width=18, stroke_fill=C.OUT)
    if lt > 0.6:
        d.rounded_rectangle([140, 1060, 940, 1200], radius=40, fill=(255, 92, 168), outline=C.OUT, width=8)
        d.text((W / 2, 1130), "Ep. 1: Cocinando sin mamá", font=C.font(54), fill="white", anchor="mm", stroke_width=4, stroke_fill=C.OUT)
    return im


def flour_toss(lt, gt):
    floury = lt > 0.75
    im = scene(gt, b={"mood": "shock" if floury else "happy", "floury": floury},
               t={"eyes": "happy", "arms_up": lt < 0.75}, props=lambda d: counter(d, flour=False))
    d = ImageDraw.Draw(im)
    if lt < 0.75:  # el saco vuela de B-0T0 a Bruno
        p = ease(lt / 0.7)
        x = TX + (BX - TX) * p
        y = 1050 - math.sin(p * math.pi) * 350 + p * 30
        ang = p * 200
        sack = Image.new("RGBA", (160, 200), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sack)
        C.RR(sd, 10, 10, 150, 190, 16, (220, 190, 140))
        sd.text((80, 100), "HARINA", font=C.font(30), fill=C.OUT, anchor="mm")
        sack = sack.rotate(ang, expand=True)
        im.paste(sack, (int(x - sack.width / 2), int(y - sack.height / 2)), sack)
    if lt > 0.65:  # nube de harina
        q = min(1, (lt - 0.65) / 1.1)
        for a, r in DUST:
            rr = 60 + q * 380 * r
            px, py = BX + math.cos(a) * rr, 1180 + math.sin(a) * rr * 0.8
            size = (70 + 60 * r) * (1 - q * 0.6)
            g = int(255 - 15 * r)
            d.ellipse([px - size, py - size, px + size, py + size], fill=(g, g, g))
    return im


def flip(lt, gt):
    base = scene(gt, b={"mood": "shock", "floury": True}, t={"eyes": "scan"}, props=lambda d: counter(d, flour=False))
    ang = ease(lt / 1.2) * 180
    im = base.rotate(ang, fillcolor=(30, 20, 40))
    if lt > 1.3:
        sh = int(30 * max(0, 1 - (lt - 1.3) / 0.8))
        im = im.transform(im.size, Image.AFFINE, (1, 0, random.randint(-sh, sh + 1), 0, 1, random.randint(-sh, sh + 1)),
                          fillcolor=(30, 20, 40))
        d = ImageDraw.Draw(im)
        if lt < 1.45:
            d.rectangle([0, 0, W, H], fill="white")
        d.text((W / 2, 960), "¡CRAAASH!", font=C.font(170), fill=(255, 70, 70), anchor="mm", stroke_width=16, stroke_fill="white")
    return im


def messy_counter(d):
    counter(d, flour=False, eggs=False)
    mess(d)


def cleaning(lt, gt):
    keep = max(0, 1 - lt / 2.2)
    tx = 560 + math.sin(lt * 9) * 330
    im = BG.copy()
    d = ImageDraw.Draw(im)
    logo(d)
    counter(d, flour=False, eggs=False)
    mess(d, keep)
    C.bruno(d, BX, FLOOR + 20, gt, mood="shock", floury=True)
    C.abuela(d, AX, FLOOR + 10, gt, mood="smug")
    for i in range(12):  # líneas de velocidad
        y = 1150 + i * 35
        d.line([(tx - 420, y), (tx - 200, y)], fill="white", width=10)
    head = C.boto(d, tx, FLOOR, gt, eyes="happy", talking=lt < 2.2, arms_up=True)
    bubble(d, "¡LIMPIANDO A MÁXIMA VELOCIDAD!", int(min(max(tx, 300), 780)), head - 30, lt / 0.25, "boto")
    return im


def ending(lt, gt):
    im = Image.new("RGB", (W, H), (124, 58, 237))
    d = ImageDraw.Draw(im)
    for i in range(14):
        a = i * math.pi / 7 + gt * 0.3
        d.pieslice([-800, 160, W + 800, 2160], math.degrees(a), math.degrees(a) + 12, fill=(140, 80, 245))
    logo(d, y=360, size=110)
    d.text((W / 2, 560), "¿Qué desastre pasará", font=C.font(64), fill="white", anchor="mm", stroke_width=5, stroke_fill=C.OUT)
    d.text((W / 2, 650), "mañana?", font=C.font(64), fill="white", anchor="mm", stroke_width=5, stroke_fill=C.OUT)
    s = 1 + 0.06 * math.sin(gt * 8)
    d.rounded_rectangle([W / 2 - 330 * s, 780 - 80 * s, W / 2 + 330 * s, 780 + 80 * s], radius=50, fill=(230, 30, 40),
                        outline="white", width=10)
    d.text((W / 2, 780), "¡SUSCRÍBETE!", font=C.font(int(84 * s)), fill="white", anchor="mm")
    C.bruno(d, 230, 1650, gt, k=0.9, mood="happy", floury=True, arms_up=True)
    C.boto(d, 560, 1650, gt, k=0.9, eyes="happy", arms_up=True)
    C.abuela(d, 870, 1650, gt, k=0.9, mood="smug")
    return im


def thumbs_up(d, cx, cy, s=1.0):
    C.E(d, cx, cy, 110 * s, 110 * s, (40, 120, 255), int(8 * s))
    C.RR(d, cx - 55 * s, cy - 15 * s, cx + 45 * s, cy + 60 * s, 18 * s, "white", int(6 * s))
    C.RR(d, cx - 80 * s, cy - 10 * s, cx - 55 * s, cy + 60 * s, 6 * s, "white", int(6 * s))
    d.polygon([(cx - 40 * s, cy - 15 * s), (cx - 10 * s, cy - 80 * s), (cx + 15 * s, cy - 70 * s), (cx + 5 * s, cy - 15 * s)],
              fill="white", outline=C.OUT, width=int(6 * s))


def cta_buttons(d, lt, gt):
    """Botones de like y suscribirse que aparecen con rebote."""
    if lt <= 0:
        return
    p = ease(lt / 0.35)
    s = p * (1 + 0.07 * math.sin(gt * 9))
    thumbs_up(d, 250, 330, s * 0.85)
    bw, bh = 300 * s, 68 * s
    d.rounded_rectangle([700 - bw, 330 - bh, 700 + bw, 330 + bh], radius=45, fill=(230, 30, 40), outline="white", width=9)
    if p > 0.5:
        d.text((700, 330), "SUSCRÍBETE", font=C.font(int(70 * s) + 1), fill="white", anchor="mm")


def cold_open(lt, gt):
    """Gancho: arranca en mitad del desastre."""
    if lt < 1.0:  # final del giro: cocina del revés + CRASH
        return flip(1.3 + lt * 0.8, gt)
    im = scene(gt, b={"mood": "sad", "floury": True, "pan": True, "talking": lt > 1.2}, t={"eyes": "x"}, tx=560,
               props=messy_counter, say=("bruno", "Vale... esto tiene una explicación.") if lt > 1.2 else None, lt=lt - 1.2)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([90, 250, 990, 390], radius=30, fill=(230, 30, 40), outline="white", width=8)
    d.text((W / 2, 320), "¿CÓMO HA PASADO ESTO?", font=C.font(64), fill="white", anchor="mm")
    return im


def rewind_fx(lt, gt):
    im = scene(gt, b={"mood": "happy"}, t={}, props=counter)
    im = im.convert("L").convert("RGB")
    d = ImageDraw.Draw(im)
    off = int(lt * 900) % 60
    for y in range(-60 + off, H, 60):
        d.rectangle([0, y, W, y + 12], fill=(255, 255, 255))
    d.text((W / 2, 900), "◀◀", font=ImageFont.truetype(MONO_F, 200), fill="white", anchor="mm", stroke_width=10, stroke_fill=C.OUT)
    d.text((W / 2, 1080), "UNOS MINUTOS ANTES...", font=C.font(78), fill=(255, 206, 40), anchor="mm", stroke_width=10, stroke_fill=C.OUT)
    return im


def build():
    ep = Episode()
    import audio as A
    hook = A.voice("bruno", "Vale... esto tiene una explicación.")
    ep.add(1.2 + len(hook) / A.SR + 0.6, cold_open, sfx=[(0.0, "crash")])
    ep.events.append((1.3, hook))
    ep.add(0.9, rewind_fx)
    ep.events.append((ep.beats[-1]["start"], A.rewind()))
    say = lambda who, text, **kw: (lambda lt, gt: scene(gt, say=(who, text), lt=lt, **kw))
    T1 = "¡Mamá no está! Hoy cocinamos NOSOTROS."
    ep.line("bruno", T1, say("bruno", T1, b={"mood": "happy", "talking": True, "arms_up": True}, t={}, props=counter))
    T2 = "Analizando... Receta: tortitas."
    ep.line("boto", T2, say("boto", T2, b={"mood": "happy"}, t={"eyes": "scan", "talking": True, "toast": "pop"}, props=counter))
    T3 = "Paso uno: echa la harina."
    ep.line("bruno", T3, say("bruno", T3, b={"mood": "happy", "talking": True}, t={}, props=counter))
    ep.add(2.2, flour_toss, sfx=[(0.0, "whoosh"), (0.7, "puff")])
    nf = lambda d: counter(d, flour=False)
    T4 = "Harina echada. Toda."
    ep.line("boto", T4, say("boto", T4, b={"mood": "shock", "floury": True}, t={"eyes": "happy", "talking": True}, props=nf))
    T5 = "Vale... ahora dale la vuelta."
    ep.line("bruno", T5, say("bruno", T5, b={"mood": "annoyed", "floury": True, "talking": True}, t={}, props=nf))
    T6 = "Entendido. Dando la vuelta a... la cocina."
    ep.line("boto", T6, say("boto", T6, b={"mood": "annoyed", "floury": True}, t={"eyes": "scan", "talking": True}, props=nf))
    ep.add(2.3, flip, sfx=[(0.0, "whoosh"), (1.3, "crash")])
    T7 = "¿Qué ha pasado aquí?"
    enter = lambda lt, gt: scene(gt, b={"mood": "shock", "floury": True, "pan": True}, t={"eyes": "x"},
                                 a={"mood": "stern", "talking": lt > 0.6}, ax=AX + (1 - ease(lt / 0.6)) * 400, tx=560,
                                 props=messy_counter, say=("abuela", T7) if lt > 0.6 else None, lt=lt - 0.6)
    ep.line("abuela", T7, enter)
    ep.beats[-1]["d"] += 0.6
    ep.events[-1] = (ep.events[-1][0] + 0.6, ep.events[-1][1])
    common = dict(tx=560, props=messy_counter)
    T8 = "Eh... ¿Tortitas?"
    ep.line("bruno", T8, say("bruno", T8, b={"mood": "sad", "floury": True, "pan": True, "talking": True}, t={"eyes": "x"},
                             a={"mood": "stern"}, **common))
    T9 = "B-0T0, recoge todo."
    ep.line("abuela", T9, say("abuela", T9, b={"mood": "sad", "floury": True, "pan": True}, t={"eyes": "normal"},
                              a={"mood": "stern", "talking": True}, **common), spoken="Boto, recoge todo.")
    T10 = "Error. Imposible."
    ep.line("boto", T10, say("boto", T10, b={"mood": "sad", "floury": True, "pan": True}, t={"eyes": "x", "talking": True},
                             a={"mood": "stern"}, **common))
    T11 = "...y luego hago tortitas."
    ep.line("abuela", T11, say("abuela", T11, b={"mood": "happy", "floury": True, "pan": True}, t={"eyes": "scan"},
                               a={"mood": "smug", "talking": True}, **common), spoken="Y luego hago tortitas.")
    clip = A.robot("¡Limpiando a máxima velocidad!")
    ep.add(3.0, cleaning, clip, sfx=[(0.3, "whoosh"), (0.9, "whoosh"), (1.5, "whoosh"), (2.3, "ding")])

    def clean_props(d):
        counter(d, flour=False, eggs=False)
        C.tortitas(d, 760, 1130, k=0.9)

    def fin(who, text, b, t, a, cta=None):
        def draw(lt, gt):
            im = scene(gt, b=b, t=t, a=a, tx=560, props=clean_props, say=(who, text), lt=lt)
            if cta is not None:
                cta_buttons(ImageDraw.Draw(im), lt - cta, gt)
            return im
        return draw

    T12 = "La abuela siempre gana..."
    ep.line("bruno", T12, fin("bruno", T12, {"mood": "sad", "floury": True, "talking": True}, {"eyes": "happy", "toast": True},
                              {"mood": "smug"}), sfx=[(0.3, "sad")])
    T13 = "Alerta. Detecto un humano que aún no ha dado like."
    ep.line("boto", T13, fin("boto", T13, {"mood": "shock", "floury": True}, {"eyes": "scan", "talking": True},
                             {"mood": "calm"}, cta=0.4), sfx=[(0.4, "pop")])
    T14 = "¡B-0T0! ¡Así no se pide!"
    ep.line("bruno", T14, fin("bruno", T14, {"mood": "annoyed", "floury": True, "talking": True}, {"eyes": "x"},
                              {"mood": "calm"}, cta=-5), spoken="¡Boto! ¡Así no se pide!")
    T15 = "Like y suscríbete, ¡que mañana Bruno la lía otra vez!"
    ep.line("abuela", T15, fin("abuela", T15, {"mood": "shock", "floury": True}, {"eyes": "happy", "toast": True},
                               {"mood": "smug", "talking": True}, cta=0.2), sfx=[(0.2, "pop")])
    T16 = "¡Oye!"
    ep.line("bruno", T16, fin("bruno", T16, {"mood": "shock", "floury": True, "talking": True, "arms_up": True},
                              {"eyes": "happy"}, {"mood": "smug"}, cta=-5), sfx=[(0.1, "boing")])
    return ep


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "/home/user/youtube/ep01_cocinando_sin_mama.mp4"
    ep = build()
    if "--frames" in sys.argv:  # vista previa de fotogramas
        for i, b in enumerate(ep.beats):
            b["draw"](min(b["d"] - 0.05, 1.0), b["start"] + 1).resize((360, 640)).save(f"/tmp/claude-0/s/143769910906/scratchpad/f{i:02d}.png")
        print(len(ep.beats), "beats", round(ep.length, 1), "s")
    else:
        print("duración", round(ep.render(out), 1), "s")
