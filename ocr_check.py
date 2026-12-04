"""OCR-check entry.png region by region against sources.txt.

Crops only the text areas (never the illustrations, which tesseract
hallucinates over) and OCRs each crop at 2x. Prints expected vs read.
"""
import subprocess
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
im = Image.open(HERE / "entry.png")

# (name, expected lines, crop box in 1024 coords)
REGIONS = [
    ("date band",
     ["FRIDAY, 4 DECEMBER 2026", "THE WORLD IN ONE DAY"],
     (0, 0, 1024, 92)),
    ("lead kicker",
     ["LEAD STORY"],
     (620, 108, 1004, 150)),
    ("lead headline+summary",
     ["KYIV MOURNS ITS DEAD",
      "Flags at half-mast as the capital marks a day of mourning "
      "for 13 people killed in two days of Russian strikes."],
     (620, 150, 1004, 512)),
    ("grid 1 venezuela",
     ["GONZALEZ RETURNS HOME",
      "Venezuela opposition leader ends two years in exile in Spain."],
     (24, 640, 338, 760)),
    ("grid 2 hormuz",
     ["HORMUZ ON EDGE",
      "Iran claims a tanker struck a naval mine and takes the US blockade to the UN."],
     (355, 640, 669, 760)),
    ("grid 3 trump",
     ["TRUMP SIGNS PERMIT LAW",
      "Energy permitting overhaul becomes law in the US."],
     (686, 640, 1000, 760)),
    ("grid 4 nvidia",
     ["NVIDIA CHIEF GRILLED",
      "Jensen Huang admits chips were smuggled into China."],
     (24, 878, 338, 998)),
    ("grid 5 kim",
     ["KIM RETURNS FROM CHINA",
      "North Korean leader ends state visit after talks with Xi Jinping."],
     (355, 878, 669, 998)),
    ("grid 6 italy",
     ["ITALY STRIKES",
      "General strike halts rail, transport and schools across Italy."],
     (686, 878, 1000, 998)),
]


def norm(s):
    return " ".join(s.split()).upper()


def ocr(box):
    crop = im.crop(box)
    crop = crop.resize((crop.width * 2, crop.height * 2), Image.LANCZOS)
    p = Path("/tmp/ocr-crop.png")
    crop.save(p)
    out = subprocess.run(["tesseract", str(p), "stdout", "--psm", "6"],
                         capture_output=True, text=True).stdout
    return norm(out)


fails = 0
for name, expected, box in REGIONS:
    read = ocr(box)
    exp = norm(" ".join(expected))
    ok = exp == read
    print(f"[{'OK ' if ok else 'FAIL'}] {name}")
    if not ok:
        fails += 1
        print(f"  expected: {exp}")
        print(f"  read:     {read}")
print(f"\n{len(REGIONS) - fails}/{len(REGIONS)} regions match exactly")
