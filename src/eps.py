"""Episodios 2, 3 y 4 de Modo Desastre."""
import math, random, sys
from PIL import ImageDraw
import chars as C
import audio as A
from kit import Story, scene, W, H, FLOOR, ease

random.seed(11)
CONFETTI = [(random.uniform(0, W), random.uniform(-1, 1), random.uniform(0.6, 1.4),
             random.choice([(255, 206, 40), (255, 92, 168), (60, 240, 255), (120, 220, 90), (255, 255, 255)]))
            for _ in range(90)]


def confetti(d, lt, y0=0):
    for x, vx, sp, col in CONFETTI:
        y = y0 + (lt * 600 * sp) % (H + 200) - 100
        xx = x + math.sin(lt * 4 * sp + x) * 40
        r = 14 * sp
        d.rectangle([xx - r, y - r / 2, xx + r, y + r / 2], fill=col)


def splat_text(d, text, color=(255, 70, 70), y=960, size=170):
    d.text((W / 2, y), text, font=C.font(size), fill=color, anchor="mm", stroke_width=16, stroke_fill="white")


# ---------------------------------------------------------------- Episodio 2: un robot en clase
def ep02():
    s = Story()
    BR, TO, AB = 240, 640, 880
    desk = lambda d, lt, gt: (C.RR(d, 160, 1330, 520, 1400, 10, (200, 140, 80)),
                              d.rectangle([190, 1400, 215, 1560], fill=C.OUT), d.rectangle([465, 1400, 490, 1560], fill=C.OUT))
    clase = lambda eyes="normal", pm="calm", **kw: [("boto", 340, {"wig": True, "eyes": eyes, **kw}), ("profe", 820, {"mood": pm})]
    s.hook("boto", "Soy Bruno. Humano normal.", "classroom", clase("happy", "stern"), "¡UN ROBOT EN MI CLASE!",
           over=desk, sfx=[(0.0, "boing")])
    s.rewind("ESTA MAÑANA...", "kitchen", [("bruno", BR, {}), ("boto", TO, {})])
    s.line("bruno", "¡Examen de mates! Necesito un plan infalible.", "kitchen", [("bruno", BR, {"mood": "shock"}), ("boto", TO, {})])
    s.line("bruno", "¡Ya está! B-0T0, hoy vas tú al cole por mí.", "kitchen",
           [("bruno", BR, {"mood": "happy", "arms_up": True}), ("boto", TO, {"eyes": "scan"})], spoken="¡Ya está! Boto, hoy vas tú al cole por mí.")
    s.line("boto", "Modo Bruno activado. Pi, pi.", "kitchen",
           [("bruno", BR, {"mood": "happy"}), ("boto", TO, {"wig": True, "eyes": "happy"})], sfx=[(0.0, "pop")])
    s.line("profe", "Bruno, ¿cuánto es 7 por 8?", "classroom", clase("normal"), over=desk,
           spoken="Bruno, ¿cuánto es siete por ocho?")
    s.line("boto", "Cincuenta y seis. Y la profe lleva un calcetín de cada color.", "classroom", clase("scan", "shock"), over=desk)
    s.line("profe", "¡Un diez! Desde hoy quiero un diez TODOS los días.", "classroom", clase("happy", "smug"), over=desk,
           sfx=[(0.1, "ding")])
    K = lambda b, t, a=None: [("bruno", BR, b), ("boto", TO if a is None else 560, t)] + ([("abuela", AB, a)] if a else [])
    s.line("boto", "Misión cumplida. La profe quiere un diez cada día.", "kitchen", K({"mood": "happy"}, {"wig": True, "eyes": "happy"}))
    s.line("bruno", "¿¡CADA DÍA!?", "kitchen", K({"mood": "shock", "arms_up": True}, {"wig": True}), sfx=[(0.1, "boing")])
    s.line("abuela", "Pues a estudiar, cariño. Yo te ayudo.", "kitchen",
           K({"mood": "sad"}, {"wig": True}, {"mood": "smug", "holding": True}))
    s.line("bruno", "Mi plan infalible... me ha dado más deberes.", "kitchen",
           K({"mood": "sad"}, {"wig": True, "eyes": "x"}, {"mood": "smug"}), sfx=[(0.3, "sad")])
    s.line("boto", "Pregunta de examen: ¿has dado like? Respuesta correcta: sí.", "kitchen",
           K({"mood": "shock"}, {"eyes": "scan"}, {"mood": "calm"}), cta=0.3, sfx=[(0.3, "pop")])
    s.line("abuela", "¡Y suscríbete, que mañana Bruno la lía otra vez!", "kitchen",
           K({"mood": "shock"}, {"eyes": "happy"}, {"mood": "smug"}), cta=-5)
    s.line("bruno", "¡Oye!", "kitchen", K({"mood": "shock", "arms_up": True}, {"eyes": "happy"}, {"mood": "smug"}), cta=-5,
           sfx=[(0.1, "boing")])
    return s.ep


# ---------------------------------------------------------------- Episodio 3: Bruno youtuber
def counter_box(d, value, lt=1.0, y=470):
    txt = f"{value:,}".replace(",", ".") + " VISITAS"
    s = 1 + 0.05 * math.sin(lt * 10)
    f = C.font(int(78 * s))
    tw = d.textlength(txt, font=f)
    d.rounded_rectangle([W / 2 - tw / 2 - 40, y - 70, W / 2 + tw / 2 + 40, y + 70], radius=35, fill="white", outline=(230, 30, 40), width=10)
    d.text((W / 2, y), txt, font=f, fill=(230, 30, 40), anchor="mm")


def rec(d, lt, gt):
    if int(gt * 2) % 2 == 0:
        C.E(d, 870, 460, 22, 22, (230, 30, 40), 4)
    d.text((905, 460), "REC", font=C.font(48), fill=(230, 30, 40), anchor="lm", stroke_width=4, stroke_fill="white")


def ep03():
    s = Story()
    BR, TO = 260, 780
    s.hook("bruno", "¿¡Un MILLÓN de visitas!?", "living",
           [("bruno", BR, {"mood": "shock", "arms_up": True}), ("abuela", 560, {"dance": True, "mood": "smug"}),
            ("boto", 880, {"eyes": "happy"})], "¡LA ABUELA SE HIZO VIRAL!",
           over=lambda d, lt, gt: counter_box(d, 1000000, gt), sfx=[(0.0, "ding")])
    s.rewind("AYER...", "living", [("bruno", BR, {}), ("boto", TO, {})])
    L = lambda b, t, **kw: dict(cast=[("bruno", BR, b), ("boto", TO, t)], **kw)
    s.line("bruno", "¡Voy a ser el youtuber más famoso del mundo!", "living",
           **L({"mood": "happy", "arms_up": True}, {"eyes": "normal"}))
    s.line("boto", "Cámara lista. Grabando.", "living", **L({"mood": "happy"}, {"eyes": "scan"}, over=rec))
    s.line("bruno", "¡Reto épico: malabares con tres huevos!", "living", **L({"mood": "happy", "arms_up": True}, {"eyes": "scan"}, over=rec))

    def juggle(lt, gt):
        hit = lt > 1.5
        def over(d, lt2, gt2):
            rec(d, lt2, gt2)
            if not hit:
                for i in range(3):
                    ph = lt * 4 + i * 2.1
                    ex = BR + math.cos(ph) * 110
                    ey = 900 - abs(math.sin(ph)) * 250 + (lt / 1.5) ** 3 * 200
                    C.E(d, ex, ey, 26, 32, (255, 250, 235))
            else:
                for i, (dx, dy) in enumerate([(-40, 0), (30, -20), (10, 30)]):
                    C.E(d, BR + dx, 1035 + dy, 45, 22, "white", 4)
                    C.E(d, BR + dx, 1035 + dy, 18, 12, (255, 190, 30), 3)
                splat_text(d, "¡CRACK!", y=760, size=150)
        return scene(gt, "living", [("bruno", BR, {"mood": "shock" if hit else "happy", "arms_up": not hit}), ("boto", TO, {"eyes": "x" if hit else "scan"})],
                     over=over, lt=lt)
    s.action(2.4, juggle, sfx=[(0.0, "whoosh"), (1.5, "crash")])
    yolk = lambda d, lt, gt: [(C.E(d, BR + dx, 1035 + dy, 45, 22, "white", 4), C.E(d, BR + dx, 1035 + dy, 18, 12, (255, 190, 30), 3))
                              for dx, dy in [(-40, 0), (30, -20), (10, 30)]] and rec(d, lt, gt)
    s.line("boto", "Visitas: dos. Una es la abuela. La otra soy yo.", "living", **L({"mood": "sad"}, {"eyes": "normal"}, over=yolk))
    s.line("bruno", "Esto no lo ve nadie... B-0T0, deja de grabar.", "living", **L({"mood": "sad"}, {"eyes": "normal"}, over=yolk),
           spoken="Esto no lo ve nadie... Boto, deja de grabar.")
    trio = lambda b, t, a: [("bruno", BR, b), ("abuela", 560, a), ("boto", 880, t)]
    s.line("boto", "Entendido. Sigo grabando.", "living",
           trio({"mood": "sad"}, {"eyes": "scan"}, {"dance": True, "mood": "smug"}), over=yolk)
    s.line("abuela", "¡Uy, esta canción me encanta!", "living",
           trio({"mood": "shock"}, {"eyes": "happy"}, {"dance": True, "mood": "smug"}), over=yolk)

    def upload(lt, gt):
        v = int(1000000 * ease((lt - 0.8) / 1.4)) if lt > 0.8 else 0
        return scene(gt, "living", trio({"mood": "shock"}, {"eyes": "happy", "talking": lt < 1.2}, {"dance": True, "mood": "smug"}),
                     over=lambda d, a, b: counter_box(d, v, gt), lt=lt)
    s.action(2.6, upload, audio=A.robot("Vídeo subido."), sfx=[(2.2, "ding")])
    M = lambda d, lt, gt: counter_box(d, 1000000, gt)
    s.line("bruno", "¿¡Un millón!? ¡Pero si era MI canal!", "living",
           trio({"mood": "shock", "arms_up": True}, {"eyes": "happy"}, {"dance": True, "mood": "smug"}), over=M, sfx=[(0.1, "boing")])
    s.line("abuela", "Cariño, el talento se tiene o no se tiene.", "living",
           trio({"mood": "sad"}, {"eyes": "happy"}, {"mood": "smug"}), over=M)
    s.line("boto", "Bruno: cero likes. Abuela: un millón. Ayuda a Bruno: dale like.", "living",
           trio({"mood": "sad"}, {"eyes": "scan"}, {"mood": "smug"}), cta=0.3, sfx=[(0.3, "pop")])
    s.line("abuela", "¡Y suscríbete para ver mi próximo baile!", "living",
           trio({"mood": "shock"}, {"eyes": "happy"}, {"dance": True, "mood": "smug"}), cta=-5)
    s.line("bruno", "¡Que el canal es MÍO!", "living",
           trio({"mood": "annoyed", "arms_up": True}, {"eyes": "happy"}, {"dance": True, "mood": "smug"}), cta=-5, sfx=[(0.1, "boing")])
    return s.ep


# ---------------------------------------------------------------- Episodio 4: la tarta sorpresa
def cake(d, x=470, y=1150, spark=False, gt=0):
    C.RR(d, x - 130, y - 120, x + 130, y, 20, (255, 170, 200))
    C.RR(d, x - 90, y - 210, x + 90, y - 120, 18, (255, 220, 235))
    for i in range(-2, 3):
        C.E(d, x + i * 50, y - 120, 18, 12, "white", 3)
    for i in (-40, 0, 40):
        C.RR(d, x + i - 8, y - 270, x + i + 8, y - 210, 4, (120, 200, 255), 3)
        C.E(d, x + i, y - 285, 9, 15, (255, 200, 40), 0)
    if spark:  # mecha con chispas
        d.line([(x + 90, y - 180), (x + 160, y - 260)], fill=C.OUT, width=8)
        for k in range(8):
            a = gt * 20 + k
            C.E(d, x + 160 + math.cos(a) * 30, y - 260 + math.sin(a * 1.3) * 30, 8, 8, (255, 220, 60), 0)


def ep04():
    s = Story()
    BR, TO, AB = 240, 640, 880
    boom = lambda d, lt, gt: (confetti(d, gt), splat_text(d, "¡PLAF!", (255, 92, 168), 1000, 150))
    s.hook("abuela", "¡La mejor fiesta de mi vida!", "kitchen",
           [("bruno", BR, {"mood": "shock", "floury": True, "arms_up": True}), ("boto", 560, {"eyes": "happy"}),
            ("abuela", AB, {"mood": "smug", "dance": True})], "¡LA TARTA EXPLOTÓ!", over=boom, sfx=[(0.0, "crash"), (0.1, "pop")])
    s.rewind("UNA HORA ANTES...", "kitchen", [("bruno", BR, {}), ("boto", TO, {})])
    K = lambda b, t, **kw: dict(cast=[("bruno", BR, b), ("boto", TO, t)], **kw)
    s.line("bruno", "Hoy es el cumple de la abuela. ¡Fiesta sorpresa!", "kitchen", **K({"mood": "happy", "arms_up": True}, {}))
    s.line("boto", "Nivel de sorpresa: ¿normal o máximo?", "kitchen", **K({"mood": "happy"}, {"eyes": "scan"}))
    s.line("bruno", "¡MÁXIMO, obviamente!", "kitchen", **K({"mood": "happy", "arms_up": True}, {"eyes": "normal"}))
    s.line("boto", "Añadiendo sorpresa a la tarta.", "kitchen",
           **K({"mood": "happy"}, {"eyes": "happy", "arms_up": True}, props=lambda d, lt, gt: cake(d, spark=lt > 0.8, gt=gt)),
           sfx=[(0.8, "pop")])
    sp = lambda d, lt, gt: cake(d, spark=True, gt=gt)
    s.line("bruno", "B-0T0... ¿por qué la tarta echa chispas?", "kitchen", **K({"mood": "shock"}, {"eyes": "happy"}, props=sp),
           spoken="Boto... ¿por qué la tarta echa chispas?")
    trio = lambda b, t, a: [("bruno", BR, b), ("boto", 560, t), ("abuela", AB, a)]
    s.line("abuela", "¿Una tarta para mí? ¡Qué bonita!", "kitchen", trio({"mood": "shock"}, {"eyes": "happy"}, {"mood": "smug"}),
           props=sp)

    def explode(lt, gt):
        hit = lt > 0.6
        im = scene(gt, "kitchen", trio({"mood": "shock", "floury": hit, "arms_up": hit}, {"eyes": "happy"}, {"mood": "smug" if hit else "calm"}),
                   props=None if hit else sp, over=(lambda d, a, b: (confetti(d, lt), splat_text(d, "¡PLAF!", (255, 92, 168), 1000, 150))) if hit else None, lt=lt)
        if 0.6 < lt < 0.75:
            ImageDraw.Draw(im).rectangle([0, 0, W, H], fill="white")
        return im
    s.action(2.0, explode, sfx=[(0.6, "crash"), (0.65, "pop"), (0.8, "puff")])
    cf = lambda d, lt, gt: confetti(d, gt)
    s.line("abuela", "¡La mejor fiesta de mi vida!", "kitchen", trio({"mood": "shock", "floury": True}, {"eyes": "happy"},
                                                                     {"mood": "smug", "dance": True}), over=cf)
    s.line("bruno", "¿Por qué siempre me toca a mí?", "kitchen", trio({"mood": "sad", "floury": True}, {"eyes": "happy"},
                                                                     {"mood": "smug"}), over=cf, sfx=[(0.3, "sad")])
    s.line("boto", "Nivel de sorpresa: máximo. Misión cumplida.", "kitchen", trio({"mood": "annoyed", "floury": True},
                                                                                  {"eyes": "happy", "toast": True}, {"mood": "smug"}), over=cf)
    s.line("boto", "Sorpresa número dos: tú das like y te suscribes.", "kitchen",
           trio({"mood": "shock", "floury": True}, {"eyes": "scan"}, {"mood": "calm"}), cta=0.3, sfx=[(0.3, "pop")])
    s.line("abuela", "¡Y mañana más desastres, cariño!", "kitchen",
           trio({"mood": "annoyed", "floury": True}, {"eyes": "happy"}, {"mood": "smug", "dance": True}), cta=-5)
    s.line("bruno", "¡Necesito una ducha!", "kitchen",
           trio({"mood": "shock", "floury": True, "arms_up": True}, {"eyes": "happy"}, {"mood": "smug"}), cta=-5, sfx=[(0.1, "boing")])
    return s.ep


EPS = {"02": (ep02, "ep02_robot_en_clase"), "03": (ep03, "ep03_abuela_viral"), "04": (ep04, "ep04_tarta_sorpresa")}

if __name__ == "__main__":
    which = sys.argv[1]
    fn, name = EPS[which]
    ep = fn()
    if "--frames" in sys.argv:
        from PIL import Image
        tiles = []
        for b in ep.beats:
            tiles.append(b["draw"](min(b["d"] - 0.05, 1.0), b["start"] + 1).resize((270, 480)))
        cols = 8
        sheet = Image.new("RGB", (cols * 270, ((len(tiles) + cols - 1) // cols) * 480))
        for i, t in enumerate(tiles):
            sheet.paste(t, ((i % cols) * 270, (i // cols) * 480))
        sheet.save(f"/tmp/claude-0/s/143769910906/scratchpad/sheet{which}.png")
        print(which, len(ep.beats), "beats", round(ep.length, 1), "s")
    else:
        print(which, "duración", round(ep.render(f"/home/user/youtube/{name}.mp4"), 1), "s")
