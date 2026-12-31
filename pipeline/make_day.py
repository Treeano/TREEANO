"""Build one day's posts (reel with voiceover, carousel, meme) from a spec JSON.

Usage: python3 make_day.py spec.json OUTDIR
Writes OUTDIR/reel.mp4, OUTDIR/carousel_01..NN.jpg, OUTDIR/meme.jpg
Needs: ffmpeg, Pillow, soundfile, numpy. Voice: one ElevenLabs mp3 per reel scene
(scene["audio"]), voice Poiison, made before running this script (see DAILY.md).
"""
import json, math, os, subprocess, sys
import numpy as np
from brand import *

spec = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- carousel
def carousel(c):
    W, H = 1080, 1350
    slides = c["slides"]
    total = len(slides) + 2

    def footer(img, n):
        d = ImageDraw.Draw(img)
        logo(img, (80, H - 130), 56)
        d.text((W - 80, H - 102), f"{n}/{total}", font=font(F_M, 30), fill=GREY, anchor="rm")

    img = base(W, H, glow_at=(W - 150, 250)); d = ImageDraw.Draw(img)
    d.text((80, 110), c["kicker"].upper(), font=font(F_B, 30), fill=MAROON_L)
    y = 330
    for ln in c["cover_lines"]:
        d.text((80, y), ln, font=font(F_X, 128), fill=WHITE); y += 140
    y = text_block(d, (80, y + 40), c["cover_italic"], font(F_I, 60), MAROON_L, W - 160, 1.2)
    text_block(d, (80, y + 50), c["cover_sub"], font(F_M, 44), GREY, W - 160)
    d.text((W - 80, H - 102), "Swipe  >", font=font(F_B, 34), fill=WHITE, anchor="rm")
    logo(img, (80, H - 130), 56)
    img.convert("RGB").save(f"{OUT}/carousel_01.jpg", quality=95)

    for i, s in enumerate(slides):
        img = base(W, H, glow_at=(120, 200)); d = ImageDraw.Draw(img)
        d.text((80, 230), f"{i + 1:02d}", font=font(F_X, 240), fill=MAROON_L)
        y = text_block(d, (80, 540), s["title"], font(F_X, 92), WHITE, W - 160, 1.08)
        y = text_block(d, (80, y + 40), s["body"], font(F_M, 48), (210, 210, 216), W - 160, 1.35)
        ff = font(F_B, 40); lines = wrap(d, s["fix"], ff, W - 240)
        fy = y + 60; ch = 60 + len(lines) * 54
        d.rounded_rectangle((80, fy, W - 80, fy + ch), 28, fill=CARD, outline=MAROON, width=3)
        for k, ln in enumerate(lines):
            d.text((120, fy + 30 + k * 54), ln, font=ff, fill=WHITE)
        footer(img, i + 2)
        img.convert("RGB").save(f"{OUT}/carousel_{i + 2:02d}.jpg", quality=95)

    img = base(W, H, glow_at=(W // 2, H // 2 - 100)); d = ImageDraw.Draw(img)
    y = 330
    for ln in c["cta_lines"]:
        d.text((80, y), ln, font=font(F_X, 92), fill=WHITE); y += 104
    y = text_block(d, (80, y), c["cta_italic"], font(F_I, 92), MAROON_L, W - 160, 1.2)
    y = text_block(d, (80, y + 40), c["cta_body"], font(F_M, 44), (210, 210, 216), W - 160, 1.35)
    by = y + 80
    d.rounded_rectangle((80, by, W - 80, by + 150), 75, fill=MAROON)
    d.text((W // 2, by + 75), c.get("cta_button", 'DM "AUDIT"'), font=font(F_X, 64), fill=WHITE, anchor="mm")
    d.text((W // 2, by + 210), "Save karein, baad mein kaam aayega", font=font(F_M, 36), fill=GREY, anchor="mm")
    footer(img, total)
    img.convert("RGB").save(f"{OUT}/carousel_{total:02d}.jpg", quality=95)


# -------------------------------------------------------------------- meme
def meme(m):
    W, H = 1080, 1350
    img = base(W, H, glow_at=(W // 2, H // 2)); d = ImageDraw.Draw(img)
    x0, x1 = 70, W - 70
    fb = font(F_M, 52); ft = font(F_B, 52)
    body = []
    for s in m["lines"]:
        body += [(ln, s) for ln in wrap(d, s, fb, x1 - x0 - 170)]
    tlines = wrap(d, m["title"], ft, x1 - x0 - 100)
    h = 210 + len(tlines) * 64 + 40 + len(body) * 80 + 40 + 2 * 52 + 70
    y0 = max(120, (H - 140 - h) // 2); y1 = y0 + h
    d.rounded_rectangle((x0, y0, x1, y1), 40, fill=CARD, outline=(52, 52, 58), width=2)
    logo(img, (x0 + 50, y0 + 50), 96, wordmark=False)
    d.text((x0 + 170, y0 + 60), "WeDo Ecom", font=font(F_B, 44), fill=WHITE)
    d.text((x0 + 170, y0 + 114), "@wedoecom0", font=font(F_R, 34), fill=GREY)
    y = y0 + 210
    for ln in tlines:
        d.text((x0 + 50, y), ln, font=ft, fill=WHITE); y += 64
    y += 40
    numbered = m.get("numbered", True)
    idx, prev = 0, None
    for ln, src in body:
        last = src == m["lines"][-1]
        if src is not prev:
            idx += 1
            if numbered:
                d.text((x0 + 50, y), f"{idx}.", font=ft, fill=MAROON_L)
        d.text((x0 + (120 if numbered else 50), y), ln, font=font(F_X if last else F_M, 52),
               fill=MAROON_L if last else (222, 222, 228))
        prev = src; y += 80
    y += 40
    for ln in wrap(d, m["footer"], font(F_R, 38), x1 - x0 - 100)[:2]:
        d.text((x0 + 50, y), ln, font=font(F_R, 38), fill=GREY); y += 52
    logo(img, (80, H - 130), 56)
    img.convert("RGB").save(f"{OUT}/meme.jpg", quality=95)


# ---------------------------------------------------------------- voiceover
def readtime(scenes):
    """No-voice reel (text + music): each scene stays on screen long enough to read."""
    import soundfile as sf
    SR = 24000; tm, t = [], 0.2
    for i, sc in enumerate(scenes):
        words = sum(len(str(it[0]).split()) for it in sc["items"] if it[1] not in ("btn", "num"))
        d = max(2.0, 0.9 + 0.36 * words) + (1.2 if any(it[1] == "btn" for it in sc["items"]) else 0)
        start = t; t += d + (0.6 if i == len(scenes) - 1 else 0.15)
        tm.append({"vo_start": start, "vo_dur": d, "end": t})
    sf.write(f"{OUT}/_vo.wav", np.zeros(int(t * SR), dtype=np.float32), SR)
    return tm


def voiceover(scenes):
    """Join the ElevenLabs voice clips (one per scene, path in scene["audio"]).
    The owner does not want any built-in/TTS voice, so a missing clip is an error."""
    import soundfile as sf
    SR = 24000; lead, gap, tail = 0.2, 0.25, 1.0
    parts, tm, t = [np.zeros(int(lead * SR))], [], lead
    for i, sc in enumerate(scenes):
        a = sc.get("audio")
        if not a or not os.path.exists(a):
            raise SystemExit(f"scene {i+1}: no ElevenLabs audio file (scene['audio']={a!r}). Do not fall back to TTS.")
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", a, "-ac", "1", "-ar", str(SR),
                              "-f", "f32le", "-"], capture_output=True, check=True).stdout
        s = np.frombuffer(raw, dtype=np.float32)
        nz = np.where(np.abs(s) > 0.01)[0]; s = s[max(0, nz[0] - 600): nz[-1] + 1200]
        d = len(s) / SR; start = t; parts.append(s); t += d
        pad = tail if i == len(scenes) - 1 else gap
        parts.append(np.zeros(int(pad * SR))); t += pad
        tm.append({"vo_start": start, "vo_dur": d, "end": t})
    sf.write(f"{OUT}/_vo.wav", np.concatenate(parts).astype(np.float32), SR)
    return tm


def music(tm, loud=False):
    import soundfile as sf
    SR = 44100; DUR = tm[-1]["end"]; n = int(DUR * SR)
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    chords = [[57, 60, 64, 69], [53, 57, 60, 65], [48, 55, 60, 64], [55, 59, 62, 67]]
    seg = 2.857; pad = np.zeros(n)
    for ci in range(int(DUR / seg) + 1):
        c = chords[ci % 4]; a = int(ci * seg * SR); b = min(n, int((ci + 1) * seg * SR) + int(0.4 * SR))
        if a >= n: break
        tt = np.arange(b - a) / SR
        env = np.minimum(1, tt / 0.6) * np.exp(-tt * 0.25)
        tone = sum(np.sin(2 * np.pi * hz(m) * tt) + 0.5 * np.sin(2 * np.pi * hz(m) * 1.003 * tt) for m in c)
        tone += 0.6 * np.sin(2 * np.pi * hz(c[0] - 12) * tt)
        fade = np.ones(b - a); fl = min(b - a, int(0.4 * SR)); fade[-fl:] = np.linspace(1, 0, fl)
        pad[a:b] += tone * env * fade
    step = seg / 8
    for i in range(int(DUR / step)):
        c = chords[int(i * step / seg) % 4]; m = c[[0, 2, 1, 3, 2, 1, 3, 2][i % 8]] + 12
        a = int(i * step * SR); L = min(n - a, int(0.5 * SR)); tt = np.arange(L) / SR
        pad[a:a + L] += 0.35 * np.sin(2 * np.pi * hz(m) * tt) * np.exp(-tt * 9)
    pad = np.convolve(pad, np.ones(6) / 6, mode="same"); pad = pad / np.abs(pad).max() * (0.42 if loud else 0.16)
    rng = np.random.default_rng(1)
    for x in tm[:-1]:
        L = int(0.45 * SR); a = int(x["end"] * SR) - L // 2
        if a < 0 or a + L > n: continue
        z = np.convolve(rng.standard_normal(L), np.ones(30) / 30, mode="same")
        pad[a:a + L] += 0.12 * z / np.abs(z).max() * np.sin(np.linspace(0, np.pi, L)) ** 2
    f = int(0.5 * SR); pad[:f] *= np.linspace(0, 1, f); f = int(1.0 * SR); pad[-f:] *= np.linspace(1, 0, f)
    sf.write(f"{OUT}/_music.wav", np.stack([pad, np.roll(pad, 300)], 1).astype(np.float32), SR)


# --------------------------------------------------------------------- reel
STY = {
    "big": (F_X, 170, WHITE), "h": (F_X, 110, WHITE), "h2": (F_X, 96, WHITE),
    "body": (F_X, 92, WHITE), "num": (F_X, 300, MAROON_L), "i": (F_I, 110, MAROON_L),
    "i2": (F_I, 96, MAROON_L), "small": (F_M, 54, GREY), "sub": (F_M, 50, GREY),
}


def reel(r):
    W, H, FPS = 1080, 1920, 30
    novoice = r.get("voice") == "none"
    tm = readtime(r["scenes"]) if novoice else voiceover(r["scenes"])
    music(tm, loud=novoice)
    S, prev = [], 0.0
    for x, sc in zip(tm, r["scenes"]):
        off = x["vo_start"] - prev
        its = []
        for it in sc["items"]:
            text, style, frac = it[0], it[1], it[2]
            delay = off + frac * x["vo_dur"] - 0.1 if frac else max(0, off - 0.15)
            its.append((text, style, delay))
        S.append((prev, x["end"], its)); prev = x["end"]
    DUR = S[-1][1]

    bg0 = Image.new("RGBA", (W, H), BG + (255,))
    sprite = Image.new("RGBA", (1400, 1400), (0, 0, 0, 0))
    ImageDraw.Draw(sprite).ellipse((300, 300, 1100, 1100), fill=MAROON + (120,))
    sprite = sprite.filter(ImageFilter.GaussianBlur(180))
    ease = lambda v: 1 - (1 - max(0, min(1, v))) ** 3
    btn_label = r.get("button", 'DM "AUDIT"')
    cache = {}

    def layout(key, items, d):
        if key in cache: return cache[key]
        blocks, total = [], 0
        for text, style, delay in items:
            if style == "btn":
                blocks.append(("btn", None, None, None, delay, 170)); total += 220; continue
            fp, size, col = STY[style]; f = font(fp, size)
            lines = wrap(d, text, f, W - 180); h = int(size * 1.15) * len(lines)
            blocks.append(("t", lines, f, col, delay, h)); total += h + 30
        y = (H - total) // 2 - 60; out = []
        for b in blocks:
            out.append(b + (y,)); y += b[5] + (50 if b[0] == "btn" else 30)
        cache[key] = out; return out

    def frame(t):
        img = bg0.copy()
        img.alpha_composite(sprite, (int(W / 2 + 260 * math.sin(t * 0.5)) - 700, int(H / 2 - 300 + 200 * math.cos(t * 0.37)) - 700))
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
        for si, (s, e, items) in enumerate(S):
            if not (s <= t < e): continue
            lt = t - s
            oa = ease((e - t) / 0.2) if t > e - 0.2 and e < DUR else 1
            for kind, lines, f, col, delay, h, y in layout(si, items, d):
                p = ease((lt - delay) / 0.35)
                if p <= 0: continue
                a = int(255 * p * oa); dy = int((1 - p) * 70)
                if kind == "btn":
                    sc = 0.85 + 0.15 * p; bw, bh = int(760 * sc), int(170 * sc)
                    xx = (W - bw) // 2; yy = y + (170 - bh) // 2
                    d.rounded_rectangle((xx, yy, xx + bw, yy + bh), bh // 2, fill=MAROON + (a,))
                    d.text((W // 2, yy + bh // 2), btn_label, font=font(F_X, int(80 * sc)), fill=WHITE + (a,), anchor="mm")
                    continue
                lh = int(f.size * 1.15)
                for i, ln in enumerate(lines):
                    d.text((W // 2, y + dy + i * lh), ln, font=f, fill=col + (a,), anchor="mt")
        img.alpha_composite(layer)
        logo(img, (W // 2 - 150, 200), 64)
        ImageDraw.Draw(img).rectangle((0, 0, int(W * t / DUR), 10), fill=MAROON_L)
        return img.convert("RGB")

    if os.environ.get("PREVIEW"):
        for s in os.environ["PREVIEW"].split(","):
            frame(float(s)).save(f"{OUT}/_preview_{s}.jpg", quality=85)

    silent = f"{OUT}/_silent.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                          "-crf", "18", "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0
    fc = ("[1:a]aresample=44100,pan=stereo|c0=c0|c1=c0,highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,"
          "volume=1.6,asplit=2[vo][sc];[2:a][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[bed];"
          "[vo][bed]amix=inputs=2:normalize=0,volume=3dB,alimiter=limit=0.95[a]")
    tmp = f"{OUT}/_reel.tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", f"{OUT}/_vo.wav", "-i", f"{OUT}/_music.wav",
                    "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-shortest", "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, f"{OUT}/reel.mp4")
    for f in ["_silent.mp4", "_vo.wav", "_music.wav"]:
        os.remove(f"{OUT}/{f}")


if __name__ == "__main__":
    only = os.environ.get("ONLY", "carousel,meme,reel").split(",")
    if "carousel" in only: carousel(spec["carousel"])
    if "meme" in only: meme(spec["meme"])
    if "reel" in only: reel(spec["reel"])
    print("built", OUT)
