#!/usr/bin/env python3
"""Render assets/demo.gif: interview -> PRD.md -> check, in one loop of at most 25 seconds.

Tools: Python 3.9+ and Pillow (`pip install pillow`). Nothing else.

Fonts (both SIL Open Font License 1.1, not stored in this repository):
  Pretendard 1.3.9      https://github.com/orioncactus/pretendard/releases
                        Pretendard-Regular.otf, Pretendard-SemiBold.otf
  JetBrains Mono 2.304  https://github.com/JetBrains/JetBrainsMono/releases
                        JetBrainsMono-Regular.ttf, JetBrainsMono-Bold.ttf

Run: put the four font files in one folder, then
  python3 assets/generate_demo.py FONT_FOLDER [STILLS_FOLDER]
STILLS_FOLDER, if given, gets one PNG per scene at the README's display size.
The folder must already exist.

It is a drawn demo, not a screen recording, but the words are real. They come from
one saved English interview (RUN below), the PRD that interview produced, and the linter
run on that PRD. quote() stops the script if a text is no longer in its source.
"…" marks a cut.
"""
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
RUN = ROOT / "evals/results/feat-adr-header/1-developer-greenfield/run-1"
OUT = ROOT / "assets/demo.gif"
if len(sys.argv) < 2:
    sys.exit(__doc__)
FONTS = Path(sys.argv[1])
STILLS = Path(sys.argv[2]) if len(sys.argv) > 2 else None

W, H, S = 720, 440, 2  # display size in the README, and the pixel scale
MARGIN = 26

# Same colors as the banners. Every text color is at least 4.5:1 on its background.
PAGE, PANEL, LINE = "#f3f5f3", "#ffffff", "#c9d0cb"
INK, MUTED, GREEN = "#1b2420", "#56615b", "#1f6548"
AMBER, AMBER_BG = "#7a4300", "#fbebc8"


def load(name, size):
    return ImageFont.truetype(str(FONTS / name), size * S, layout_engine=ImageFont.Layout.BASIC)


BODY, STRONG = load("Pretendard-Regular.otf", 16), load("Pretendard-SemiBold.otf", 16)
CHIP, CHIP_ON = load("Pretendard-Regular.otf", 15), load("Pretendard-SemiBold.otf", 15)
MONO, MONO_BOLD = load("JetBrainsMono-Regular.ttf", 14), load("JetBrainsMono-Bold.ttf", 14)

# ---- sources ----
MESSAGES = [m["text"] for m in json.loads((RUN / "transcript.json").read_text(encoding="utf-8"))["messages"]]
PRD = (RUN / "PRD.md").read_text(encoding="utf-8").splitlines()
LINT = subprocess.run([sys.executable, ROOT / "skills/prd-maker/scripts/validate_prd.py", RUN / "PRD.md"],
                      capture_output=True, encoding="utf-8", check=True).stdout.splitlines()


def quote(text, source):
    """Return text, after checking that its pieces between "…" are in source, in order."""
    at = 0
    for piece in text.split("…"):
        found = source.find(piece.strip(), at)
        if found < 0:
            sys.exit(f"not in its source: {piece.strip()!r}")
        at = found + len(piece.strip())
    return text


def said(number, text):
    return quote(text, MESSAGES[number])


def lint(start, text=None):
    line = next(x for x in LINT if x.strip().startswith(start))
    return quote(text or line, line)


# ---- drawing ----
def write(d, x, y, text, font=BODY, fill=INK):
    """Draw text at (x, y) in display pixels and return the x where it ends."""
    end = x + font.getlength(text) / S
    if end > W - MARGIN + 6 or y > H - 24:
        sys.exit(f"does not fit: {text!r}")
    d.text((x * S, y * S), text, font=font, fill=fill)
    return end


def marked(d, x, y, text, font):
    """Draw text and give a trailing (assumption) its own background."""
    head, mark, _ = text.partition("(assumption)")
    x = write(d, x, y, head, font)
    if mark:
        end = x + font.getlength(mark) / S
        d.rounded_rectangle([(x - 4) * S, (y - 2) * S, (end + 4) * S, (y + 20) * S], 4 * S, fill=AMBER_BG)
        write(d, x, y, mark, font, AMBER)


def page(active):
    img = Image.new("RGB", (W * S, H * S), PAGE)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W * S - 1, H * S - 1], fill=PANEL, outline=LINE, width=S)
    d.rectangle([S, S, W * S - 1 - S, 44 * S], fill=PAGE)
    d.line([0, 44 * S, W * S, 44 * S], fill=LINE, width=S)
    x = MARGIN
    for i, name in enumerate(("1  Interview", "2  PRD.md", "3  Check"), 1):
        on = i == active
        end = write(d, x, 13, name, STRONG if on else BODY, GREEN if on else MUTED)
        if on:
            d.rectangle([x * S, 41 * S, end * S, 44 * S], fill=GREEN)
        x = end + 34
    return img


frames = []  # (image, milliseconds)


def show(img, ms):
    """Fade from the last picture to img, then hold it. ms includes the fade."""
    if frames:
        last = frames[-1][0]
        for step in (0.33, 0.67):
            frames.append((Image.blend(last, img, step), 60))
        ms -= 120
    frames.append((img.copy(), ms))


def interview():
    img = page(1)
    d = ImageDraw.Draw(img)
    left = 124

    def who(y, name):
        write(d, MARGIN, y, name, STRONG, GREEN if name == "prd-maker" else MUTED)

    def chips(y, names, chosen=None):
        x = left
        for i, name in enumerate(names):
            on = i == chosen
            width = CHIP_ON.getlength(name) / S + 22
            d.rounded_rectangle([x * S, y * S, (x + width) * S, (y + 28) * S], 5 * S,
                                fill=GREEN if on else PANEL, outline=GREEN if on else LINE, width=S)
            write(d, x + 11, y + 5, name, CHIP_ON if on else CHIP, PANEL if on else INK)
            x += width + 9

    who(60, "You")
    x = write(d, left, 61, "/prd-maker", MONO_BOLD, GREEN)
    idea = said(0, "I want a Slack bot that pings reviewers when a GitHub PR has been waiting for review…")
    first = idea.index(" when")
    write(d, x + 7, 60, idea[:first])
    write(d, left, 83, idea[first + 1:])
    show(img, 1200)

    who(121, "prd-maker")
    write(d, left, 121, said(3, "Where should the bot ping a reviewer…?"))
    where = [said(3, "DM to each reviewer (Recommended)"), said(3, "Team channel @mention"), "…"]
    chips(149, where)
    show(img, 1000)
    chips(149, where, 0)
    who(189, "You")
    write(d, left, 189, said(4, "DM to each reviewer."))
    show(img, 500)

    write(d, left, 214, "…", fill=MUTED)
    who(249, "prd-maker")
    ask = said(13, "Can GitHub send webhooks to a service running in your in-house Kubernetes cluster?")
    cut = ask.index(" your in-house")
    write(d, left, 249, ask[:cut])
    write(d, left, 272, ask[cut + 1:])
    webhooks = [said(13, x) for x in ("No, outbound only", "Yes, it's reachable", "Not sure")]
    chips(300, webhooks)
    show(img, 3000)
    chips(300, webhooks, 2)
    who(342, "You")
    write(d, left, 342, said(14, "I haven't decided that, so go with \"Not sure\"."))
    show(img, 500)
    who(388, "prd-maker")
    reply = said(15, "Polling it is, marked as an assumption.")
    d.rounded_rectangle([(left - 8) * S, 380 * S, (left + STRONG.getlength(reply) / S + 8) * S, 415 * S],
                        5 * S, fill=AMBER_BG)
    write(d, left, 388, reply, STRONG, AMBER)
    show(img, 3300)
    return img


def document():
    img = page(2)
    d = ImageDraw.Draw(img)
    left = 66

    def row(y, number, text, font=BODY):
        write(d, MARGIN, y + 1, f"{number:>3}", MONO, MUTED)
        for i, part in enumerate(quote(text.replace("\n", " "), PRD[number - 1]) and text.split("\n")):
            marked(d, left + (11 if i else 0), y + 23 * i, part, font)

    row(60, 1, "# PR Review Reminder Bot PRD", STRONG)
    row(95, 23, "## 4. Non-Goals", STRONG)
    row(120, 25, "- This version sends one DM per review request and does not repeat reminders.")
    row(145, 26, "- This version does not include a snooze button.")
    write(d, left, 165, "…", fill=MUTED)
    show(img, 2600)
    row(202, 33, "## 5. Technical Constraints & Prior Decisions", STRONG)
    row(227, 49, "- The bot polls the GitHub API every 5 minutes, because it is not known\n"
                 "whether GitHub can reach the cluster with webhooks. … (assumption)")
    write(d, left, 270, "…", fill=MUTED)
    show(img, 2800)
    row(307, 68, "### Phase 1: Overdue review DM", STRONG)
    row(332, 86, "**Acceptance criteria:**", STRONG)
    row(357, 93, "- [ ] With 2 pending reviewers on an overdue PR, each gets exactly 1 DM. …")
    row(382, 96, "- [ ] A draft PR triggers 0 DMs.")
    write(d, left, 402, "…", fill=MUTED)
    show(img, 3200)
    return img


def check():
    img = page(3)
    d = ImageDraw.Draw(img)
    write(d, MARGIN, 58, "validate_prd.py PRD.md", MONO_BOLD, GREEN)
    y = 84
    for n in range(1, 7):
        line = lint(f"PASS - CHECK {n} ")
        write(d, MARGIN, y, lint(f"PASS - CHECK {n} ", line[:line.index("):") + 2] + " …"), MONO)
        y += 22
    show(img, 1100)
    y += 10
    write(d, MARGIN, y, lint("ASSUMPTIONS"), MONO_BOLD)
    write(d, MARGIN, y + 19, "  …", MONO, MUTED)
    marked(d, MARGIN, y + 46, "  " + lint("L48:", "L48: - The summary is posted at 09:00 team time, … (assumption)"), MONO)
    marked(d, MARGIN, y + 71, "  " + lint("L49:", "L49: - The bot polls the GitHub API every 5 minutes, … (assumption)"), MONO)
    write(d, MARGIN, y + 90, "  …", MONO, MUTED)
    show(img, 1500)
    y += 124
    d.line([MARGIN * S, y * S, (W - MARGIN) * S, y * S], fill=LINE, width=S)
    write(d, MARGIN, y + 14, "Read it yourself", STRONG, MUTED)
    x = write(d, 168, y + 15, "/prd-to-html", MONO_BOLD, GREEN)
    write(d, x + 12, y + 14, "→ PRD.html")
    show(img, 700)
    write(d, MARGIN, y + 44, "In a new session", STRONG, MUTED)
    write(d, 168, y + 45, "build this PRD", MONO_BOLD, GREEN)
    show(img, 3200)
    return img


scenes = [interview(), document(), check()]
total = sum(ms for _, ms in frames)
assert total <= 25000, total

# One palette for every frame: each flat color, and the steps between the pairs that meet at
# text edges and in fades. Flat areas stay exact, so nothing flickers.
colors = []
for fg, bg in ((INK, PANEL), (MUTED, PANEL), (GREEN, PANEL), (LINE, PANEL), (AMBER_BG, PANEL),
               (AMBER, AMBER_BG), (GREEN, PAGE), (MUTED, PAGE), (LINE, PAGE)):
    start, end = ImageColor.getrgb(fg), ImageColor.getrgb(bg)
    for i in range(9):
        step = [round(p + (q - p) * i / 8) for p, q in zip(start, end)]
        # Pillow's color match is coarse, so a step this close to the background would tint it.
        colors += end if max(abs(p - q) for p, q in zip(step, end)) < 8 else step
palette = Image.new("P", (1, 1))
palette.putpalette(colors)
images = [f.quantize(palette=palette, dither=Image.Dither.NONE) for f, _ in frames]
images[0].save(OUT, save_all=True, append_images=images[1:], duration=[ms for _, ms in frames],
               loop=0, disposal=1, optimize=False)
if STILLS:
    for name, scene in zip(("1-interview", "2-prd", "3-check"), scenes):
        scene.resize((W, H), Image.Resampling.LANCZOS).save(STILLS / f"scene-{name}.png")
print(f"{OUT.relative_to(ROOT)}: {W * S}x{H * S}, {len(frames)} frames, {total / 1000} s, {OUT.stat().st_size / 1024:.0f} KB")
