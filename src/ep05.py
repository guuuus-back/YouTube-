"""Episodio 5: ¡Apagón en Navidad!"""
import math, random, sys
from PIL import Image, ImageDraw, ImageChops, ImageFilter
import chars as C
import audio as A
from kit import Story, scene, W, H, FLOOR, ease

BR, TX, TO, AB = 230, 540, 840, 540
random.seed(3)
TREE_LIGHTS = []
for i in range(60):
    yy = random.uniform(560, 1250)
    half = (yy - 520) * 0.42
    TREE_LIGHTS.append((TX + random.uniform(-half, half) * 0.9, yy, random.random()))
COLS = [(255, 70, 70), (255, 220, 60), (60, 200, 255), (120, 255, 120), (255, 120, 220)]


def tree(d, lt, gt, n=8, star=True):
    d.rectangle([TX - 30, 1250, TX + 30, 1330], fill=(110, 70, 40), outline=C.OUT, width=6)
    for i, (top, bot, w) in enumerate([(500, 820, 220), (680, 1040, 290), (880, 1260, 360)]):
        d.polygon([(TX, top), (TX - w, bot), (TX + w, bot)], fill=(40, 150, 70), outline=C.OUT, width=7)
    for k, (x, y, ph) in enumerate(TREE_LIGHTS[:n]):
        on = math.sin(gt * 6 + ph * 10) > -0.3
        col = COLS[k % len(COLS)] if on else (90, 90, 90)
        C.E(d, x, y, 13, 13, col, 3)
    if star:
        pts = [(TX + math.cos(a) * r, 470 + math.sin(a) * r)
               for i in range(10) for a, r in [(-math.pi / 2 + i * math.pi / 5, 60 if i % 2 == 0 else 26)]]
        d.polygon(pts, fill=(255, 210, 40), outline=C.OUT, width=5)


def light_strings(d, gt, count):
    """Guirnaldas de luces por toda la casa (y encima de Bruno)."""
    for s in range(count):
        y0 = 300 + s * 140
        for i in range(19):
            x = i * 60
            y = y0 + 50 * math.sin(i / 18 * math.pi) + (s % 2) * 30
            if i:
                d.line([(x - 60, yp), (x, y)], fill=(30, 60, 30), width=4)
            on = math.sin(gt * 9 + i + s) > -0.2
            C.E(d, x, y + 14, 11, 15, COLS[(i + s) % 5] if on else (80, 80, 80), 3)
            yp = y


def darken(im, lights):
    """Apagón: todo oscuro salvo los puntos de luz [(x, y, radio)]."""
    mask = Image.new("L", (W, H), 45)
    md = ImageDraw.Draw(mask)
    for x, y, r in lights:
        for k in range(10, 0, -1):
            rr = r * k / 10
            md.ellipse([x - rr, y - rr, x + rr, y + rr], fill=int(45 + 210 * (1 - k / 10) ** 0.6))
    mask = mask.filter(ImageFilter.GaussianBlur(25))
    dark = ImageChops.multiply(im, Image.merge("RGB", (mask, mask, mask)))
    return dark


def boto_glow(lt, gt):
    return [(TO, 1340, 160)]


def dark_scene(cast, say, candle=False, glow=True):
    def draw(lt, gt):
        im = scene(gt, "living", cast, say=None, props=lambda d, a, b: tree(d, a, b, n=0, star=False), lt=lt)
        lights = boto_glow(lt, gt) if glow else []
        if candle:
            lights.append((AB - 95, 1150, 330 + 15 * math.sin(gt * 13)))
        im = darken(im, lights)
        d = ImageDraw.Draw(im)
        if candle:
            C.RR(d, AB - 108, 1150, AB - 82, 1230, 4, (255, 250, 230), 3)
            C.E(d, AB - 95, 1135 + math.sin(gt * 13) * 2, 9, 17, (255, 190, 40), 0)
        if say:  # el bocadillo se ve aunque esté oscuro
            from engine import bubble
            from kit import FLOOR_OFF, HEAD_OFF, DRAW
            who, text = say
            tmp = Image.new("RGB", (W, H)); td = ImageDraw.Draw(tmp)
            for w, x, kw in cast:
                if w == who:
                    y = DRAW[w](td, x, FLOOR + FLOOR_OFF[w], gt, **kw)
                    bubble(d, text, x, y + HEAD_OFF[w], lt / 0.25, who)
        from engine import logo
        logo(d)
        return im
    return draw


def build():
    s = Story()
    ep = s.ep
    # gancho: apagón total, solo brillan los ojos de B-0T0
    hook_text = "¿¡Quién ha apagado la Navidad!?"
    clip = A.voice("bruno", hook_text)
    cast_dark = [("bruno", BR, {"mood": "shock", "arms_up": True}), ("boto", TO, {"eyes": "x"})]

    def hook(lt, gt):
        im = dark_scene(cast_dark, ("bruno", hook_text))(lt + 0.25, gt)
        from kit import banner
        banner(ImageDraw.Draw(im), "¡APAGÓN EN NAVIDAD!")
        return im
    ep.add(len(clip) / A.SR + 0.5, hook, sfx=[(0.0, "crash")])
    ep.events.append((0.1, clip))
    s.rewind("UNA HORA ANTES...", "living", [("bruno", BR, {}), ("boto", TO, {})], props=lambda d, a, b: tree(d, a, b, 6))

    few = lambda d, lt, gt: tree(d, lt, gt, 6)
    K = lambda b, t, **kw: dict(cast=[("bruno", BR, b), ("boto", TO, t)], **kw)
    s.line("bruno", "¡A decorar! Quiero el árbol más brillante del barrio.", "living", **K({"mood": "happy", "arms_up": True}, {}, props=few))
    s.line("boto", "Objetivo: árbol más brillante del barrio. Calculando.", "living", **K({"mood": "happy"}, {"eyes": "scan"}, props=few))
    s.line("bruno", "¡Pon TODAS las luces que encuentres!", "living", **K({"mood": "happy", "arms_up": True}, {"eyes": "scan"}, props=few))
    s.line("boto", "Todas las luces. Entendido.", "living", **K({"mood": "happy"}, {"eyes": "happy", "arms_up": True}, props=few))

    def lights_up(lt, gt):
        n = int(6 + 54 * ease(lt / 1.2))
        strings = int(min(8, max(0, (lt - 1.0) * 6)))
        im = scene(gt, "living", [("bruno", BR, {"mood": "shock" if lt > 1.3 else "happy"}), ("boto", TO, {"eyes": "happy", "arms_up": True})],
                   props=lambda d, a, b: tree(d, a, b, n), over=lambda d, a, b: light_strings(d, gt, strings), lt=lt)
        if lt > 2.4:
            d = ImageDraw.Draw(im)
            d.text((W / 2, 1000), "¡ZAS!", font=C.font(190), fill=(255, 230, 60), anchor="mm", stroke_width=16, stroke_fill=C.OUT)
        if lt > 2.7:
            im = darken(im, [])
        return im
    ep.add(3.2, lights_up, sfx=[(0.2, "pop"), (0.6, "pop"), (1.0, "pop"), (1.4, "ding"), (2.4, "crash")])

    dark2 = [("bruno", BR, {"mood": "annoyed"}), ("boto", TO, {"eyes": "x"})]
    T5 = "¡B-0T0! ¿Qué has hecho?"
    ep.line("bruno", T5, dark_scene(dark2, ("bruno", T5)), spoken="¡Boto! ¿Qué has hecho?")
    T6 = "Árbol más brillante del barrio: conseguido. Durante tres segundos."
    ep.line("boto", T6, dark_scene([("bruno", BR, {"mood": "annoyed"}), ("boto", TO, {"eyes": "happy", "talking": True})], ("boto", T6)))
    dark3 = lambda b, t, a: [("bruno", BR, b), ("abuela", AB, a), ("boto", TO, t)]
    T7 = "Tranquilos, tengo velas... y galletas."
    ep.line("abuela", T7, dark_scene(dark3({"mood": "sad"}, {"eyes": "normal"}, {"mood": "smug", "holding": True, "talking": True}),
                                     ("abuela", T7), candle=True))
    T8 = "Bueno... así también es bonito."
    ep.line("bruno", T8, dark_scene(dark3({"mood": "happy", "talking": True}, {"eyes": "happy"}, {"mood": "smug", "holding": True}),
                                    ("bruno", T8), candle=True))
    T9 = "Aunque también podemos subir el interruptor."
    ep.line("abuela", T9, dark_scene(dark3({"mood": "happy"}, {"eyes": "normal"}, {"mood": "smug", "holding": True, "talking": True}),
                                     ("abuela", T9), candle=True), sfx=[(2.3, "ding")])
    full = lambda d, lt, gt: tree(d, lt, gt, 60)
    trio = lambda b, t, a: [("bruno", BR, b), ("abuela", AB, a), ("boto", TO, t)]
    s.line("bruno", "¿¡Había un interruptor!?", "living", trio({"mood": "shock", "arms_up": True}, {"eyes": "x"}, {"mood": "smug"}),
           props=full, sfx=[(0.1, "boing")])
    s.line("boto", "Consejo: apaga las luces que no uses... pero enciende el like.", "living",
           trio({"mood": "happy"}, {"eyes": "scan"}, {"mood": "calm"}), props=full, cta=0.3, sfx=[(0.3, "pop")])
    s.line("abuela", "¡Y suscríbete, cariño! ¡Feliz Navidad!", "living",
           trio({"mood": "happy"}, {"eyes": "happy", "toast": True}, {"mood": "smug", "dance": True}), props=full, cta=-5)
    s.line("bruno", "¡Feliz Navidad!", "living",
           trio({"mood": "happy", "arms_up": True}, {"eyes": "happy", "arms_up": True}, {"mood": "smug", "dance": True}),
           props=full, cta=-5, sfx=[(0.1, "ding")])
    return ep


if __name__ == "__main__":
    ep = build()
    if "--frames" in sys.argv:
        tiles = [b["draw"](min(b["d"] - 0.05, 1.0), b["start"] + 1).resize((270, 480)) for b in ep.beats]
        cols = 8
        sheet = Image.new("RGB", (cols * 270, ((len(tiles) + cols - 1) // cols) * 480))
        for i, t in enumerate(tiles):
            sheet.paste(t, ((i % cols) * 270, (i // cols) * 480))
        sheet.save("/tmp/claude-0/s/143769910906/scratchpad/sheet05.png")
        print(len(ep.beats), "beats", round(ep.length, 1), "s")
    else:
        print("duración", round(ep.render("/home/user/youtube/ep05_apagon_navidad.mp4"), 1), "s")
