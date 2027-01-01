#!/usr/bin/env python3
"""Render assets/demo.gif: one chat where seven messages appear one at a time, then PRD.md.

Tools: Python 3.9+ and Pillow (`pip install pillow`). Nothing else.

Font (SIL Open Font License 1.1, not stored in this repository):
  Pretendard 1.3.9  https://github.com/orioncactus/pretendard/releases
                    Pretendard-Regular.otf, Pretendard-SemiBold.otf

Run: put the two font files in one folder, then
  python3 assets/generate_demo.py FONT_FOLDER

It is a drawn demo, not a screen recording. The words are a real Korean test run,
translated and shortened, with some questions skipped:
  https://github.com/jcmaker/prd-maker-evals/blob/main/results/feat-mark-once/2-non-developer-vague/run-1/transcript.json
A model played the user in that run. The "message" numbers below count from 0 in its
"messages" list, and the "line" numbers count from 1 in the PRD.md that the run wrote, in the
same folder. "/prd-maker" and "PRD.md is ready." were added for the demo.
"""
import sys
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/demo.gif"
if len(sys.argv) != 2:
    sys.exit(__doc__)
FONTS = Path(sys.argv[1])

W, H, S = 720, 560, 2  # display size in the README, and the pixel scale
SCROLL = 206  # how far the chat moves up for the last message
TALL = H + SCROLL  # height of the whole chat
MARGIN, PAD = 24, 14

# Same colors as the banners. Every text color is at least 4.5:1 on its background.
PAGE, PANEL, LINE = "#f3f5f3", "#ffffff", "#c9d0cb"
INK, MUTED, GREEN, MARK = "#1b2420", "#56615b", "#1f6548", "#d9eadf"


def load(weight, size):
    return ImageFont.truetype(str(FONTS / f"Pretendard-{weight}.otf"), size * S, layout_engine=ImageFont.Layout.BASIC)


BODY, STRONG = load("Regular", 18), load("SemiBold", 18)
SMALL, SMALL_STRONG, NAME = load("Regular", 16), load("SemiBold", 16), load("SemiBold", 14)

OPTIONS = ("1. I can't tell who they are", "2. Paper stamp cards are a hassle", "3. …")
CARD = [
    # line 1, shortened
    [("PRD.md", SMALL_STRONG), ("  Bakery stamp card", SMALL)],
    # line 41
    [("Non-Goals", SMALL_STRONG), (" · No customer app in this version. Customers do not install an app.", SMALL)],
    # line 33, shortened
    [("Core features", SMALL_STRONG), (" · One stamp for each purchase ", SMALL), ("(assumption)", SMALL_STRONG)],
    # line 80
    [("Phase 1", SMALL_STRONG), (" · ", SMALL), ("[ ]", SMALL),
     ("Enter 4 digits, and the customer appears with no more taps", SMALL)],
]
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
    # added, with CARD under it
    ("prd-maker", [("PRD.md is ready.", STRONG)], 6400),
]
FADE = (0.33, 0.67)
FADE_MS = 70
SCROLL_STEPS, SCROLL_MS = 12, 50


def box(d, x, y, width, height, fill, outline=None):
    if x + width > W - MARGIN or y + height > TALL - MARGIN:
        sys.exit(f"does not fit: {width:.0f}x{height} at {x:.0f},{y}")
    d.rounded_rectangle([x * S, y * S, (x + width) * S, (y + height) * S], 10 * S, fill=fill, outline=outline, width=S)


def write(d, x, middle, parts, fill=INK):
    """Draw parts on one line centered at middle and return the x where they end."""
    for words, font in parts:
        end = x + font.getlength(words) / S
        if words == "[ ]":  # an empty checkbox, drawn
            d.rounded_rectangle([x * S, (middle - 8) * S, (x + 15) * S, (middle + 7) * S], 3 * S,
                                fill=PANEL, outline=MUTED, width=3)
            x += 22
            continue
        if words == "(assumption)":
            d.rounded_rectangle([(x - 3) * S, (middle - 13) * S, (end + 3) * S, (middle + 13) * S], 5 * S, fill=MARK)
            d.text((x * S, middle * S), words, font=font, fill=GREEN, anchor="lm")
            x = end + 4
            continue
        d.text((x * S, middle * S), words, font=font, fill=fill, anchor="lm")
        x = end
    return x


def screen(count):
    """The whole chat with its first count messages, TALL high."""
    img = Image.new("RGB", (W * S, TALL * S), PAGE)
    d = ImageDraw.Draw(img)
    scratch = ImageDraw.Draw(Image.new("RGB", (1, 1)))  # to measure lines
    y = MARGIN - 4
    for i, (name, parts, _) in enumerate(CHAT[:count]):
        you, options, card = name == "You", i == 1, i == len(CHAT) - 1
        write(d, MARGIN + 2, y + 8, [(name, NAME)], MUTED)
        y += 21
        height = 86 if options else 189 if card else 40
        inner = write(scratch, 0, 0, parts)
        if options:
            inner = max(inner, sum(SMALL.getlength(o) / S + 32 for o in OPTIONS) - 8)
        if card:
            wide = max(write(scratch, 0, 0, line) for line in CARD) + 2 * PAD
            inner = max(inner, wide)
        box(d, MARGIN, y, inner + 2 * PAD, height, GREEN if you else PANEL, None if you else LINE)
        x = MARGIN + PAD
        write(d, x, y + 20, parts, PANEL if you else INK)
        if card:
            box(d, x, y + 41, wide, 134, PAGE, LINE)
            for n, line in enumerate(CARD):
                write(d, x + PAD, y + 63 + 30 * n, line)
        for n, option in enumerate(OPTIONS if options else ()):
            picked = n == 1 and count > 2  # the next message picks option 2
            chip = SMALL.getlength(option) / S + 24
            box(d, x, y + 41, chip, 33, GREEN if picked else PANEL, GREEN if picked else LINE)
            write(d, x + 12, y + 57.5, [(option, SMALL)], PANEL if picked else INK)
            x += chip + 8
        y += height + 16
    return img


def view(img, top=0):
    """The part of the chat that is on screen when it has moved up by top."""
    return img.crop((0, round(top * S), W * S, round(top * S) + H * S))


chats = [screen(count) for count in range(1, len(CHAT) + 1)]
# The first message is there from the start, so a paused GIF is not empty.
frames = [(view(chats[0]), CHAT[0][2])]  # (image, milliseconds)
for before, after, (_, _, hold) in zip(chats, chats[1:-1], CHAT[1:-1]):
    frames += [(view(Image.blend(before, after, step)), FADE_MS) for step in FADE]
    frames.append((view(after), hold))
for n in range(1, SCROLL_STEPS):  # the last message fades in while the chat moves up
    t = n / SCROLL_STEPS
    frames.append((view(Image.blend(chats[-2], chats[-1], min(1, 2 * t)), SCROLL * t * t * (3 - 2 * t)), SCROLL_MS))
frames.append((view(chats[-1], SCROLL), CHAT[-1][2]))

total = sum(ms for _, ms in frames)
assert total <= 28000, total
assert all(hold >= 2500 for _, _, hold in CHAT) and CHAT[-1][2] >= 4000, "too fast to read"
blank = [(W * S * 20, ImageColor.getrgb(PAGE))]  # 10 display pixels with nothing in them
assert frames[-SCROLL_STEPS - 1][0].crop((0, (H - 10) * S, W * S, H * S)).getcolors() == blank, "message 6 does not fit"
assert frames[-1][0].crop((0, 0, W * S, 10 * S)).getcolors() == blank, "a message is cut at the top"
assert frames[-1][0].crop((0, (H - 10) * S, W * S, H * S)).getcolors() == blank, "the card does not fit"

# One palette for every frame: each flat color, and the steps between the pairs that meet at
# text edges and in fades. Flat areas stay exact, so nothing flickers.
colors = []
for fg, bg in ((INK, PANEL), (INK, PAGE), (GREEN, PANEL), (LINE, PANEL), (MARK, PANEL), (GREEN, MARK),
               (GREEN, PAGE), (MUTED, PAGE), (LINE, PAGE), (MUTED, PANEL), (MARK, PAGE)):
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
