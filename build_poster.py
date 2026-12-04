"""Draw the 4 December 2026 world-news poster (1024x1024) with PIL.

Texts come verbatim from sources.txt in this directory (the single source
of truth, written before any design). Illustrations in illus/ were generated
in this session, one per story, all text-free; every word on the poster is
drawn here from sources.txt, character for character.

Layout: navy date band on top, one dominant lead story (big picture left,
big headline right), then a 3x2 grid of the other six stories below.
Run:  python3 build_poster.py   -> writes entry.png in this directory.
"""
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
W, H = 1024, 1024
PAPER = (247, 243, 234)
NAVY = (27, 42, 74)
INK = (26, 26, 26)
MUTED = (90, 90, 90)
OCHRE = (201, 138, 43)
RULE = (180, 175, 160)

FONT_DIR = "/usr/share/fonts/truetype/liberation"
BOLD = f"{FONT_DIR}/LiberationSans-Bold.ttf"
REG = f"{FONT_DIR}/LiberationSans-Regular.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, lines, x, y, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def cover(im, tw, th):
    """Centre-crop to the target aspect, then resize (LANCZOS)."""
    iw, ih = im.size
    scale = max(tw / iw, th / ih)
    nw, nh = round(iw * scale), round(ih * scale)
    im = im.resize((nw, nh), Image.LANCZOS)
    left = (nw - tw) // 2
    top = (nh - th) // 2
    return im.crop((left, top, left + tw, top + th))


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- Date band -------------------------------------------------------
    d.rectangle([0, 0, W, 88], fill=NAVY)
    d.rectangle([0, 88, W, 92], fill=OCHRE)
    date_f = font(BOLD, 40)
    sub_f = font(BOLD, 21)
    date = "FRIDAY, 4 DECEMBER 2026"
    sub = "THE WORLD IN ONE DAY"
    d.text(((W - d.textlength(date, font=date_f)) / 2, 10),
           date, font=date_f, fill=(255, 255, 255))
    d.text(((W - d.textlength(sub, font=sub_f)) / 2, 56),
           sub, font=sub_f, fill=(214, 178, 110))

    # ---- Lead story ------------------------------------------------------
    kyiv = Image.open(HERE / "illus" / "media-generation-01-kyiv-0-4fa72974-0885-4d2b-9918-4bcffbee543a.png").convert("RGB")
    img.paste(cover(kyiv, 576, 392), (24, 108))
    d.rectangle([24, 108, 24 + 576, 108 + 392], outline=NAVY, width=2)

    tx = 624
    kicker_f = font(BOLD, 22)
    d.text((tx, 112), "LEAD STORY", font=kicker_f, fill=OCHRE)
    d.line([tx, 144, 1000, 144], fill=RULE, width=2)

    head_f = font(BOLD, 56)
    head_lines = wrap(d, "KYIV MOURNS ITS DEAD", head_f, 1000 - tx)
    y = draw_wrapped(d, head_lines, tx, 158, head_f, NAVY, 62)

    sum_f = font(REG, 25)
    sum_lines = wrap(
        d,
        "Flags at half-mast as the capital marks a day of mourning "
        "for 13 people killed in two days of Russian strikes.",
        sum_f, 1000 - tx)
    draw_wrapped(d, sum_lines, tx, y + 16, sum_f, INK, 32)

    d.line([24, 516, 1000, 516], fill=NAVY, width=3)

    # ---- Grid of six stories --------------------------------------------
    stories = [
        ("media-generation-02-venezuela-0-cddd7d44-130f-4eec-822b-c1a331c5068e.png",
         "GONZALEZ RETURNS HOME",
         "Venezuela opposition leader ends two years in exile in Spain."),
        ("media-generation-03-hormuz-0-ec5ca6de-01cd-45b8-a075-fbc5965b0aec.png",
         "HORMUZ ON EDGE",
         "Iran claims a tanker struck a naval mine and takes the US blockade to the UN."),
        ("media-generation-04-trump-0-c20bdbf7-d3fc-41b0-99e4-d9711a6d1393.png",
         "TRUMP SIGNS PERMIT LAW",
         "Energy permitting overhaul becomes law in the US."),
        ("media-generation-05-nvidia-0-760b469d-d94f-4686-b973-270797e3f8af.png",
         "NVIDIA CHIEF GRILLED",
         "Jensen Huang admits chips were smuggled into China."),
        ("media-generation-06-kim-0-402ab041-f604-4f27-a7af-885427fc0bc2.png",
         "KIM RETURNS FROM CHINA",
         "North Korean leader ends state visit after talks with Xi Jinping."),
        ("media-generation-07-italy-0-3a818af5-3d52-4e88-b25a-5045444dc964.png",
         "ITALY STRIKES",
         "General strike halts rail, transport and schools across Italy."),
    ]

    gh_f = font(BOLD, 26)
    gs_f = font(REG, 20)
    cell_w, cell_h = 314, 228
    img_h = 108
    for i, (fname, headline, summary) in enumerate(stories):
        col, row = i % 3, i // 3
        cx = 24 + col * (cell_w + 17)
        cy = 532 + row * (cell_h + 10)
        pic = Image.open(HERE / "illus" / fname).convert("RGB")
        img.paste(cover(pic, cell_w, img_h), (cx, cy))
        d.rectangle([cx, cy, cx + cell_w, cy + img_h], outline=NAVY, width=1)
        hy = cy + img_h + 8
        h_lines = wrap(d, headline, gh_f, cell_w)
        y2 = draw_wrapped(d, h_lines, cx, hy, gh_f, NAVY, 30)
        s_lines = wrap(d, summary, gs_f, cell_w)
        draw_wrapped(d, s_lines, cx, y2 + 2, gs_f, INK, 24)

    img.save(HERE / "entry.png", optimize=True)
    print(f"wrote entry.png {img.size}")


if __name__ == "__main__":
    main()
