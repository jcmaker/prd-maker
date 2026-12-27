#!/usr/bin/env python3
"""Render assets/demo.gif: one chat screen where seven messages appear one at a time.

Tools: Python 3.9+ and Pillow (`pip install pillow`). Nothing else.

Font (SIL Open Font License 1.1, not stored in this repository):
  Pretendard 1.3.9  https://github.com/orioncactus/pretendard/releases
                    Pretendard-Regular.otf, Pretendard-SemiBold.otf

Run: put the two font files in one folder, then
  python3 assets/generate_demo.py FONT_FOLDER

It is a drawn demo, not a screen recording. The words are a real Korean test run,
translated and shortened, with some questions skipped:
  evals/results/feat-mark-once/2-non-developer-vague/run-1/transcript.json
A model played the user in that run. The "message" numbers below count from 0 in its
"messages" list. "/prd-maker" and the last line were added for the demo.
"""
import sys
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/demo.gif"
if len(sys.argv) != 2:
    sys.exit(__doc__)
FONTS = Path(sys.argv[1])

W, H, S = 720, 624, 2  # display size in the README, and the pixel scale
MARGIN, PAD = 24, 14

# Same colors as the banners. Every text color is at least 4.5:1 on its background.
PAGE, PANEL, LINE = "#f3f5f3", "#ffffff", "#c9d0cb"
INK, MUTED, GREEN, MARK = "#1b2420", "#56615b", "#1f6548", "#d9eadf"


def load(weight, size):
    return ImageFont.truetype(str(FONTS / f"Pretendard-{weight}.otf"), size * S, layout_engine=ImageFont.Layout.BASIC)


BODY, STRONG = load("Regular", 18), load("SemiBold", 18)
OPTION, NAME = load("Regular", 16), load("SemiBold", 14)

OPTIONS = ("1. I can't tell who they are", "2. Paper stamp cards are a hassle", "3. …")
# (speaker, [(text, font)], milliseconds it stays before the next message starts)
CHAT = [
    # message 0; "/prd-maker" added
    ("You", [("/prd-maker", STRONG), (" I run a bakery. I want something to keep track of my regulars.", BODY)], 3200),
    # message 1, with OPTIONS under it
    ("prd-maker", [("What is the biggest problem with your regulars today?", BODY)], 4200),
    # message 2
    ("You", [("2. Customers keep losing their paper stamp cards.", BODY)], 2900),
    # message 7
    ("prd-maker", [("How about one stamp for each purchase?", BODY)], 2700),
    # message 8
    ("You", [("I haven't decided that yet.", BODY)], 2600),
    # message 9
    ("prd-maker", [("No problem. I will write it down as ", BODY), ("(assumption)", STRONG),
                   (", so you can change it later.", BODY)], 4000),
    # added
    ("prd-maker", [("PRD.md is ready.", STRONG)], 4200),
]
FADE = (0.33, 0.67)
FADE_MS = 70


def box(d, x, y, width, height, fill, outline=None):
    if x + width > W - MARGIN or y + height > H - MARGIN:
        sys.exit(f"does not fit: {width:.0f}x{height} at {x:.0f},{y}")
    d.rounded_rectangle([x * S, y * S, (x + width) * S, (y + height) * S], 10 * S, fill=fill, outline=outline, width=S)


def text(d, x, middle, words, font, fill):
    """Draw words centered on the line at middle and return the x where they end."""
    d.text((x * S, middle * S), words, font=font, fill=fill, anchor="lm")
    return x + font.getlength(words) / S


def screen(count):
    """The chat with its first count messages."""
    img = Image.new("RGB", (W * S, H * S), PAGE)
    d = ImageDraw.Draw(img)
    y = MARGIN - 4
    for i, (name, parts, _) in enumerate(CHAT[:count]):
        you, options = name == "You", i == 1
        text(d, MARGIN + 2, y + 8, name, NAME, MUTED)
        y += 21
        height = 86 if options else 40
        width = sum(font.getlength(words) for words, font in parts) / S + 2 * PAD + 4 * any(w == "(assumption)" for w, _ in parts)
        if options:
            width = max(width, sum(OPTION.getlength(o) / S + 32 for o in OPTIONS) - 8 + 2 * PAD)
        box(d, MARGIN, y, width, height, GREEN if you else PANEL, None if you else LINE)
        x = MARGIN + PAD
        for words, font in parts:
            marked = words == "(assumption)"
            if marked:
                d.rounded_rectangle([(x - 3) * S, (y + 7) * S, (x + font.getlength(words) / S + 3) * S, (y + 33) * S],
                                    5 * S, fill=MARK)
            x = text(d, x, y + 20, words, font, PANEL if you else GREEN if marked else INK) + 4 * marked
        x = MARGIN + PAD
        for n, option in enumerate(OPTIONS if options else ()):
            picked = n == 1 and count > 2  # the next message picks option 2
            chip = OPTION.getlength(option) / S + 24
            box(d, x, y + 41, chip, 33, GREEN if picked else PANEL, GREEN if picked else LINE)
            text(d, x + 12, y + 57.5, option, OPTION, PANEL if picked else INK)
            x += chip + 8
        y += height + 16
    return img


frames = []  # (image, milliseconds)
for number, (_, _, hold) in enumerate(CHAT, 1):
    img = screen(number)
    if frames:  # the first message is there from the start, so a paused GIF is not empty
        last = frames[-1][0]
        frames += [(Image.blend(last, img, step), FADE_MS) for step in FADE]
    frames.append((img, hold))
total = sum(ms for _, ms in frames)
assert total <= 25000, total
assert all(hold >= 2500 for _, _, hold in CHAT), "too fast to read"

# One palette for every frame: each flat color, and the steps between the pairs that meet at
# text edges and in fades. Flat areas stay exact, so nothing flickers.
colors = []
for fg, bg in ((INK, PANEL), (GREEN, PANEL), (LINE, PANEL), (MARK, PANEL), (GREEN, MARK),
               (GREEN, PAGE), (MUTED, PAGE), (LINE, PAGE)):
    start, end = ImageColor.getrgb(fg), ImageColor.getrgb(bg)
    for i in range(9):
        step = [round(p + (q - p) * i / 8) for p, q in zip(start, end)]
        # Pillow's color match is coarse, so a step this close to a background would tint it.
        near = [b for b in map(ImageColor.getrgb, (PAGE, PANEL)) if max(abs(p - q) for p, q in zip(step, b)) < 8]
        colors += near[0] if near else step
palette = Image.new("P", (1, 1))
palette.putpalette(colors)
images = [f.quantize(palette=palette, dither=Image.Dither.NONE) for f, _ in frames]
images[0].save(OUT, save_all=True, append_images=images[1:], duration=[ms for _, ms in frames],
               loop=0, disposal=1, optimize=False)
print(f"{OUT.relative_to(ROOT)}: {W * S}x{H * S}, {len(frames)} frames, {total / 1000} s, {OUT.stat().st_size / 1024:.0f} KB")
