"""Música, efectos y voz robótica, generados con numpy y espeak-ng."""
import subprocess, wave, os, tempfile
import numpy as np

SR = 44100


def tone(freq, dur, kind="square", vol=0.3):
    t = np.arange(int(SR * dur)) / SR
    if kind == "square":
        w = np.sign(np.sin(2 * np.pi * freq * t))
    elif kind == "tri":
        w = 2 * np.abs(2 * ((freq * t) % 1) - 1) - 1
    else:
        w = np.sin(2 * np.pi * freq * t)
    env = np.minimum(1, np.minimum(t / 0.01, (dur - t) / 0.05).clip(0))
    return w * env * vol


def music(dur):
    """Bucle alegre tipo chiptune."""
    notes = [523, 659, 784, 659, 587, 698, 880, 698, 523, 659, 784, 1046, 988, 784, 659, 587]
    bass = [131, 131, 175, 175, 147, 147, 196, 196]
    beat = 0.2
    out = np.zeros(int(SR * dur) + SR)
    i = 0
    while i * beat < dur:
        s = int(i * beat * SR)
        n = tone(notes[i % len(notes)], beat * 0.9, "square", 0.05)
        out[s:s + len(n)] += n
        if i % 2 == 0:
            b = tone(bass[(i // 2) % len(bass)], beat * 1.8, "tri", 0.10)
            out[s:s + len(b)] += b
        if i % 4 == 2:  # caja de ritmo
            nz = np.random.uniform(-1, 1, int(SR * 0.05)) * np.linspace(0.08, 0, int(SR * 0.05))
            out[s:s + len(nz)] += nz
        i += 1
    return out[:int(SR * dur)]


def sfx(name):
    t = lambda d: np.arange(int(SR * d)) / SR
    if name == "ding":
        x = t(0.8); return (np.sin(2 * np.pi * 1320 * x) + 0.5 * np.sin(2 * np.pi * 1980 * x)) * np.exp(-x * 5) * 0.4
    if name == "puff":
        x = t(0.7); nz = np.random.uniform(-1, 1, len(x))
        nz = np.convolve(nz, np.ones(30) / 30, "same"); return nz * np.exp(-x * 5) * 1.8
    if name == "crash":
        x = t(1.2); nz = np.random.uniform(-1, 1, len(x)) * np.exp(-x * 3) * 0.7
        clang = np.sin(2 * np.pi * (900 - 500 * x) * x) * np.exp(-x * 4) * 0.4
        return nz + clang
    if name == "whoosh":
        x = t(0.5); nz = np.random.uniform(-1, 1, len(x))
        nz = np.convolve(nz, np.ones(8) / 8, "same"); return nz * np.sin(np.pi * x / 0.5) * 0.6
    if name == "boing":
        x = t(0.6); f = 220 + 120 * np.sin(2 * np.pi * 8 * x) * np.exp(-x * 4)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 4) * 0.5
    if name == "pop":
        x = t(0.15); return np.sin(2 * np.pi * (300 + 2000 * x) * x) * np.exp(-x * 25) * 0.5
    if name == "sad":
        x = t(1.4); f = np.where(x < 0.35, 392, np.where(x < 0.7, 370, np.where(x < 1.05, 349, 330)))
        return np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.12 * np.exp(-((x % 0.35) * 3))
    raise ValueError(name)


def blips(text, seed=0, base=520):
    """Voz tipo 'balbuceo' de videojuego para Bruno y la abuela."""
    rng = np.random.default_rng(seed)
    out = []
    for ch in text:
        if ch.isalpha():
            out.append(tone(base * rng.uniform(0.85, 1.25), 0.055, "tri", 0.12))
            out.append(np.zeros(int(SR * 0.015)))
        elif ch in " ,":
            out.append(np.zeros(int(SR * 0.04)))
        elif ch in ".!?…":
            out.append(np.zeros(int(SR * 0.12)))
    return np.concatenate(out) if out else np.zeros(1)


def robot(text):
    """Voz de B-0T0: espeak-ng + modulación metálica."""
    fd, path = tempfile.mkstemp(suffix=".wav"); os.close(fd)
    subprocess.run(["espeak-ng", "-v", "es+robosoft", "-s", "150", "-p", "40", "-w", path, text], check=True)
    with wave.open(path) as w:
        sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768
    os.remove(path)
    x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x)  # resample
    tt = np.arange(len(x)) / SR
    x = x * (0.6 + 0.4 * np.sin(2 * np.pi * 60 * tt))  # anillo metálico
    return x * 1.6


def mix(track, clip, at):
    s = int(at * SR)
    e = min(len(track), s + len(clip))
    if s < len(track):
        track[s:e] += clip[:e - s]


def write(track, path):
    track = track / max(1, np.abs(track).max() / 0.95)
    data = (track * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data.tobytes())


PIPER_MODEL = "/home/user/youtube/voices/voice-es-carlfm-x-low/es-carlfm-x-low.onnx"
VOICES = {  # (tono, velocidad, filtro extra)
    "bruno": (1.55, 1.12, "aecho=0.8:0.6:20:0.15"),
    "abuela": (1.32, 0.92, "vibrato=f=5.5:d=0.25"),
    "profe": (1.42, 1.02, "aecho=0.8:0.5:12:0.1"),
}


def voice(who, text):
    """Voz de personaje: Piper TTS + cambio de tono estilo dibujos animados."""
    pitch, tempo, extra = VOICES[who]
    fd, raw = tempfile.mkstemp(suffix=".wav"); os.close(fd)
    fd, out = tempfile.mkstemp(suffix=".wav"); os.close(fd)
    subprocess.run(["python3", "-m", "piper", "-m", PIPER_MODEL, "-f", raw], input=text.encode(), check=True,
                   capture_output=True)
    af = f"asetrate={int(16000 * pitch)},aresample={SR},atempo={tempo / pitch:.4f},{extra},highpass=f=120"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", af, "-ac", "1", "-ar", str(SR), out], check=True)
    with wave.open(out) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768
    os.remove(raw); os.remove(out)
    return x / max(1e-6, np.abs(x).max()) * 0.9


def rewind():
    t = np.arange(int(SR * 0.9)) / SR
    f = 1800 - 1500 * t / 0.9
    return np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.08 + np.random.uniform(-1, 1, len(t)) * 0.05
