"""Psych Check slide generator (rebuilt 11 Dec 2026).

Usage:  python3 psychcheck.py post.json out_dir [--jpg] [--tall]
Makes slide_01 (cover), slide_02..slide_05 (items), slide_06 (score) at 1080x1920.
--jpg also writes JPEG copies (TikTok's posting API wants JPEG/WebP, not PNG).
--tall makes 886x1920 slides. Tested 11 Dec 2026: it cropped worse, so keep the default.
(The "boxed" look on API posts was caused by a long caption, not the image size.)

post.json:
{"num": 8, "title": "...", "task": "How many ...?",
 "items": [{"you": "...", "found": "...", "src": "Author, Journal (Year)"}, ...4 items],
 "send": "the friend who ...", "next": "Psych Check #9, ..."}

Fonts: Lora-Variable.ttf and Poppins-{Medium,Bold}.ttf. Looked for in ./fonts first,
then /usr/share/fonts/truetype/google-fonts.
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
PAPER = (243, 236, 223); INK = (28, 26, 23); BODY = (58, 53, 47)
MUTED = (110, 103, 94); ACCENT = (217, 70, 43)
X0, X1 = 100, 940

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIRS = [os.path.join(HERE, "fonts"), "/usr/share/fonts/truetype/google-fonts"]


def _font_path(name):
    for d in FONT_DIRS:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    raise FileNotFoundError(f"Font {name} not found in {FONT_DIRS}")


def serif(size, weight=b"Bold"):
    f = ImageFont.truetype(_font_path("Lora-Variable.ttf"), size)
    f.set_variation_by_name(weight)
    return f


def sans(size, style="Medium"):
    return ImageFont.truetype(_font_path(f"Poppins-{style}.ttf"), size)


def paper():
    img = Image.new("RGB", (W, H), PAPER)
    grain = Image.effect_noise((W, H), 9).convert("L")
    tint = Image.new("RGB", (W, H), (226, 216, 198))
    return Image.composite(tint, img, grain.point(lambda v: int(max(0, v - 120) * 0.35)))


def _greedy(d, words, font, maxw):
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines


def wrap(d, text, font, maxw):
    """Balanced wrap: same number of lines as greedy, but with even line lengths."""
    words = text.split()
    base = _greedy(d, words, font, maxw)
    if len(base) < 2:
        return base
    lo, hi = maxw * 0.4, maxw
    for _ in range(18):
        mid = (lo + hi) / 2
        if len(_greedy(d, words, font, mid)) <= len(base):
            hi = mid
        else:
            lo = mid
    return _greedy(d, words, font, hi)


def set_canvas(tall=False):
    global W, X0, X1
    if tall:
        W, X0, X1 = 886, 72, 820
    else:
        W, X0, X1 = 1080, 100, 940


def block(d, y, text, font, fill, lh=1.2, maxw=None):
    maxw = maxw or (X1 - X0)
    lines = wrap(d, text, font, maxw)
    asc = font.getbbox("Hg")[3]
    for ln in lines:
        d.text((X0, y), ln, font=font, fill=fill)
        y += int(asc * lh)
    return y


def lines_h(d, text, font, lh, maxw=None):
    maxw = maxw or (X1 - X0)
    return len(wrap(d, text, font, maxw)) * int(font.getbbox("Hg")[3] * lh)


def layout(d, els, top=280, bottom=1400):
    """els = [(height, draw_fn(y), gap_after)]. Centres the stack between top and bottom;
    if bottom <= top the stack is anchored at top."""
    total = sum(h + g for h, _, g in els) - (els[-1][2] if els else 0)
    y = top if bottom <= top else max(top, top + (bottom - top - total) // 2)
    for h, fn, g in els:
        fn(y)
        y += h + g


def T(d, text, font, fill, lh=1.2):
    return (lines_h(d, text, font, lh), lambda y: block(d, y, text, font, fill, lh=lh))


def TAG(d, text, size=38, fill=ACCENT):
    f = sans(size, "Bold")

    def draw(y):
        x = X0
        for ch in text.upper():
            d.text((x, y), ch, font=f, fill=fill)
            x += d.textlength(ch, font=f) + 5
    return (int(size * 1.25), draw)


def RULE(d):
    return (6, lambda y: d.rectangle([X0, y, X0 + 120, y + 6], fill=ACCENT))


def checkbox(d, x, y, s, stroke=8):
    d.rounded_rectangle([x, y, x + s, y + s], radius=int(s * 0.16), outline=ACCENT, width=stroke)


def BOXES(d, n, s=88):
    return (s, lambda y: [checkbox(d, X0 + i * (s + 30), y, s, stroke=7) for i in range(n)])


def ARROWTEXT(d, text, size=40):
    f = sans(size, "Medium")

    def draw(y):
        d.text((X0, y), text, font=f, fill=MUTED)
        x = X0 + d.textlength(text, font=f) + 22
        cy = y + int(size * 0.72)
        d.line([(x, cy), (x + 56, cy)], fill=MUTED, width=4)
        d.line([(x + 40, cy - 14), (x + 56, cy), (x + 40, cy + 14)], fill=MUTED, width=4)
    return (int(size * 1.3), draw)


def SCORE(d, n):
    f = serif(260)

    def draw(y):
        d.line([(X0, y + 250), (X0 + 190, y + 250)], fill=ACCENT, width=14)
        d.text((X0 + 220, y), f"/ {n}", font=f, fill=ACCENT)
    return (300, draw)


def _g(el, gap):
    return (el[0], el[1], gap)


def _fit_title(d, text, size=132):
    """Shrink the cover title until its longest word fits the text width."""
    while size > 80 and max(d.textlength(w, font=serif(size)) for w in text.split()) > X1 - X0:
        size -= 4
    return serif(size)


def cover(p, out):
    img = paper(); d = ImageDraw.Draw(img)
    n = len(p["items"])
    layout(d, [
        _g(TAG(d, f"Psych Check #{p['num']}"), 34),
        _g(T(d, p["title"], _fit_title(d, p["title"]), INK, 1.1), 56),
        _g(T(d, p["task"], sans(58), BODY, 1.3), 48),
        _g(BOXES(d, n), 110),
        _g(ARROWTEXT(d, "Swipe and count"), 0),
    ])
    path = os.path.join(out, "slide_01.png"); img.save(path); return path


def item(p, i, it, out):
    img = paper(); d = ImageDraw.Draw(img)
    n = len(p["items"])
    src = it.get("src")
    cb = 104 if src else 124  # smaller box + higher start keeps the source line above TikTok's caption area
    stmt = serif(104)
    if len(wrap(d, it["you"], stmt, X1 - X0)) > 3:
        stmt = serif(92)
    layout(d, [
        _g(TAG(d, f"{i} of {n}", 36, MUTED), 40),
        (cb, lambda y: checkbox(d, X0, y, cb, stroke=9), 44 if src else 56),
        _g(T(d, it["you"], stmt, INK, 1.12), 56 if src else 64),
        _g(RULE(d), 44),
        _g(TAG(d, "What the research found", 34), 22),
        _g(T(d, it["found"], sans(50), BODY, 1.42), 22 if src else 0),
    ] + ([_g(T(d, "Source: " + src, sans(32), MUTED, 1.35), 0)] if src else []),
        top=250 if src else 300, bottom=0)
    path = os.path.join(out, f"slide_{i + 1:02d}.png"); img.save(path); return path


def score(p, out):
    img = paper(); d = ImageDraw.Draw(img)
    n = len(p["items"])
    layout(d, [
        _g(TAG(d, f"Psych Check #{p['num']}"), 34),
        _g(T(d, "Your score", serif(116), INK), 30),
        _g(SCORE(d, n), 90),
        _g(T(d, "Comment your number.", sans(62, "Bold"), INK, 1.25), 26),
        _g(T(d, f"Then send this to {p['send']}.", sans(50), BODY, 1.38), 64),
        _g(RULE(d), 44),
        _g(T(d, f"Tomorrow: {p['next']}. Follow so you don't miss it.", sans(42), MUTED, 1.4), 0),
    ])
    path = os.path.join(out, f"slide_{n + 2:02d}.png"); img.save(path); return path


def build(p, out, jpg=False):
    os.makedirs(out, exist_ok=True)
    paths = [cover(p, out)]
    for i, it in enumerate(p["items"], start=1):
        paths.append(item(p, i, it, out))
    paths.append(score(p, out))
    if jpg:
        for pth in paths:
            Image.open(pth).convert("RGB").save(pth[:-4] + ".jpg", quality=92)
    return paths


if __name__ == "__main__":
    post = json.load(open(sys.argv[1]))
    set_canvas(tall="--tall" in sys.argv)
    print("\n".join(build(post, sys.argv[2], jpg="--jpg" in sys.argv)))
