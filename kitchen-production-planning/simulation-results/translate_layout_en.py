"""Overlay English object labels on the FlexSim layout screenshot.

Reads model/original_pt/layout_current_group.png (Portuguese FlexSim labels) and
writes model/layout_current_group.png with the same labels in English.
Run from kitchen-production-planning/simulation-results/:  python -I translate_layout_en.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "model" / "original_pt" / "layout_current_group.png"
DST = ROOT / "model" / "layout_current_group.png"

# (portuguese text, english text, centre x, centre y)
LABELS = [
    ("Alunos chegando no Bandeco", "Students arriving at the canteen", 1265, 46),
    ("Fila alunos no bandeco", "Student queue", 1316, 136),
    ("Arroz", "Rice", 219, 148),
    ("Arroz cru", "Raw rice", 366, 176),
    ("Feijao", "Beans", 166, 288),
    ("Feijão cru", "Raw beans", 338, 298),
    ("Triagem", "Sorting", 494, 268),
    ("Arroz pós triagem", "Rice after sorting", 606, 320),
    ("Panela arroz", "Rice pot", 740, 183),
    ("Panela feijão", "Beans pot", 746, 316),
    ("Estoque final feijão", "Beans final stock", 893, 293),
    ("Cuba arroz", "Rice tray", 1133, 183),
    ("Cuba feijão", "Beans tray", 1148, 298),
    ("Montagem da refeição", "Meal assembly", 1462, 341),
    ("Frango", "Chicken", 136, 466),
    ("Frango cru", "Raw chicken", 277, 476),
    ("Panela frango", "Chicken pot", 445, 489),
    ("Frango cozido", "Cooked chicken", 585, 471),
    ("Forno frango", "Chicken oven", 721, 489),
    ("Estoque final frango", "Chicken final stock", 900, 465),
    ("Cuba proteína", "Protein tray", 1175, 452),
    ("Salada", "Salad", 106, 703),
    ("Salada estoque 1", "Salad stock 1", 254, 714),
    ("Lavagem salada", "Salad washing", 445, 730),
    ("Salada estoque 2", "Salad stock 2", 614, 709),
    ("Corte salada", "Salad cutting", 745, 730),
    ("Estoque final salada", "Salad final stock", 941, 701),
    ("Cuba salada", "Salad tray", 1229, 684),
]

img = Image.open(SRC).convert("RGB")
d = ImageDraw.Draw(img)


def load_font(size):
    """Arial on Windows; fall back to the DejaVu Sans bundled with matplotlib (Linux, Docker)."""
    try:
        return ImageFont.truetype("arial.ttf", size)
    except OSError:
        import matplotlib
        return ImageFont.truetype(str(Path(matplotlib.get_data_path()) / "fonts" / "ttf" / "DejaVuSans.ttf"), size)


font = load_font(15)
font_pt = load_font(17)
for pt, en, cx, cy in LABELS:
    wpt = d.textlength(pt, font=font_pt) * 1.05
    wen = d.textlength(en, font=font)
    w = max(wpt, wen) + 26
    box = (cx - w / 2, cy - 13, cx + w / 2, cy + 13)
    d.rounded_rectangle(box, radius=5, fill=(228, 228, 228))
    d.text((cx, cy), en, font=font, fill=(20, 20, 20), anchor="mm")
img.save(DST)
print("wrote", DST)
