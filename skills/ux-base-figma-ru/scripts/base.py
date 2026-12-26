#!/usr/bin/env python3
"""Контраст и проверка шрифтов на кириллицу. Без зависимостей и сети.

  base.py contrast "#767676" "#FFFFFF"
  base.py font "Manrope" "DM Sans"
  base.py fonts [--category serif|sans|mono|display|handwriting] [--limit 20]
"""
import argparse, csv, os, re, sys

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "fonts-cyrillic.csv")

def lum(h):
    h = h.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if not re.fullmatch(r"[0-9a-fA-F]{6}", h):
        sys.exit(f"Нужен цвет вида #RRGGBB без прозрачности, а не «{h}»")
    v = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    v = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in v]
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]

def contrast(a, b):
    x, y = sorted((lum(a), lum(b)), reverse=True)
    r = (x + 0.05) / (y + 0.05)
    # отбрасываем, а не округляем: 4,499 не должно выглядеть как 4,5
    print(f"{int(r * 100) / 100:.2f}:1".replace(".", ","))
    print("Обычный текст (4,5):", "да" if r >= 4.5 else "нет")
    print("Крупный текст и иконки (3):", "да" if r >= 3 else "нет")

def rows():
    with open(DATA, encoding="utf-8") as f:
        return list(csv.DictReader(f))

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    c = s.add_parser("contrast"); c.add_argument("text"); c.add_argument("background")
    o = s.add_parser("font"); o.add_argument("names", nargs="+")
    l = s.add_parser("fonts"); l.add_argument("--category", default=""); l.add_argument("--limit", type=int, default=20)
    a = p.parse_args()
    if a.cmd == "contrast":
        contrast(a.text, a.background)
    elif a.cmd == "font":
        by = {r["family"].lower(): r for r in rows()}
        for n in a.names:
            r = by.get(n.strip().lower())
            if r:
                print(f"{r['family']}: кириллица есть, начертания {r['styles']}")
            else:
                print(f"{n}: в списке Google Fonts с кириллицей не найден")
    else:
        q = a.category.lower()
        for r in [r for r in rows() if r["category"].lower().startswith(q)][:a.limit]:
            print(f"{r['family']} ({r['category']})")

if __name__ == "__main__":
    main()
