from PIL import Image, ImageDraw, ImageFont, ImageFilter

BG = (14, 14, 16)          # #0E0E10 site theme colour
MAROON = (122, 31, 43)     # logo circle
MAROON_L = (176, 58, 74)   # lighter accent for text on dark
WHITE = (245, 245, 247)
GREY = (150, 150, 158)
CARD = (26, 26, 30)

F_X = "/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf"
F_B = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
F_M = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
F_R = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
F_I = "/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf"


def font(path, size):
    f = ImageFont.truetype(path, size)
    if "Lora" in path:
        try:
            f.set_variation_by_name("Medium Italic")
        except Exception:
            pass
    return f


def wrap(draw, text, fnt, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, xy, text, fnt, fill, maxw, lh=1.15):
    x, y = xy
    for ln in wrap(draw, text, fnt, maxw):
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += int(fnt.size * lh)
    return y


def glow(img, center, r, color, alpha=70):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx, cy = center
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=color + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(r // 2))
    img.alpha_composite(layer)


def logo(img, xy, size=64, wordmark=True):
    d = ImageDraw.Draw(img)
    x, y = xy
    d.ellipse((x, y, x + size, y + size), fill=MAROON)
    f = font(F_X, int(size * 0.5))
    d.text((x + size / 2, y + size / 2 + 2), "W.", font=f, fill=WHITE, anchor="mm")
    if wordmark:
        fw = font(F_B, int(size * 0.42))
        d.text((x + size + 18, y + size / 2), "WeDo Ecom", font=fw, fill=WHITE, anchor="lm")


def base(w, h, glow_at=None):
    img = Image.new("RGBA", (w, h), BG + (255,))
    if glow_at:
        glow(img, glow_at, int(w * 0.45), MAROON, 90)
    return img
