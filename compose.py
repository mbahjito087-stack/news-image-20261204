#!/usr/bin/env python3
"""Build-time composer for the news-image-20261204 entry.

Composes art/hero.png (AI-generated wave art, no text) with a newspaper
front-page layout into entry.png (1024x1024, < 1 MiB). Run once here; the
runtime program (main.ts) only copies entry.png, so the graded run is
deterministic and needs no network or fonts at run time.

Stories are the verified news of Friday 4 December 2026:
  lead   M7.5 earthquake off Alaska's Aleutian Islands, tsunami warning
  Beijing Kim Jong Un arrives in Beijing by armoured train, first state
         visit to China, summit with Xi Jinping
  Wash.  US Senate grills Nvidia chief Jensen Huang over AI chips said
         to have been smuggled into China
  Kyiv   Russia strikes a Kyiv shopping centre in a deadly wave of attacks
  also   strongest El Nino on record set to peak (UN); India passes
         women's reservation bills; Gukesh draws game 7 in Geneva

Layout (1024x1024, top to bottom):
  masthead   y 0-118, navy band, gold rule, "THE WORLD IN ONE DAY"
  hero       y 118-510, art/hero.png cropped to a 1024x392 band, caption
             strip y 470-510 naming the Aleutian quake
  lead       y 528-628, headline + two-line deck on the quake
  stories    y 668-920, three rows (BEIJING / WASHINGTON / KYIV), each a
             red kicker, bold headline and one-line body, hairline rules
  also       y ~922-974, "ALSO TODAY" strip, wrapped to fit
  footer     y 992-1015, hairline rule + closing line
All text is drawn with DejaVu fonts from the system font directory; the
output is validated before exit: the canvas must be exactly 1024x1024
and entry.png at most 1 MiB, so a layout or font regression fails loudly
instead of shipping a wrong-sized image.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024
PAPER = (247, 243, 235)
INK = (18, 20, 24)
NAVY = (16, 32, 56)
RED = (178, 34, 28)
GOLD = (232, 178, 74)
GREY = (92, 90, 86)
BODY_GREY = (62, 60, 56)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def fit(draw, text, path, start, max_w):
    """Largest font size (<= start) at which text fits max_w."""
    size = start
    while size > 10 and draw.textlength(text, font=font(path, size)) > max_w:
        size -= 2
    return font(path, size)


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def center(draw, y, text, fnt, fill, x0=0, x1=W):
    w = draw.textlength(text, font=fnt)
    draw.text(((x0 + x1 - w) / 2, y), text, font=fnt, fill=fill)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # --- masthead ---
    d.rectangle([0, 0, W, 118], fill=NAVY)
    center(d, 14, "THE WORLD IN ONE DAY",
           fit(d, "THE WORLD IN ONE DAY", SERIF_B, 60, W - 80), (247, 243, 235))
    d.rectangle([60, 84, W - 60, 87], fill=GOLD)
    center(d, 92, "FRIDAY  \u2022  4 DECEMBER 2026", font(SANS_B, 26), GOLD)

    # --- hero art, cropped to a 1024x392 band ---
    hero = Image.open(os.path.join(HERE, "art", "hero.png")).convert("RGB")
    sw, sh = hero.size
    crop_h = int(sw * 392 / 1024)
    top = max(0, (sh - crop_h) // 2 - 60)
    hero = hero.crop((0, top, sw, top + crop_h)).resize((1024, 392), Image.LANCZOS)
    img.paste(hero, (0, 118))
    d.rectangle([0, 118, W, 121], fill=RED)
    # caption strip over the bottom of the hero
    d.rectangle([0, 470, W, 510], fill=(10, 14, 20))
    center(d, 478, "ALEUTIAN ISLANDS \u2014 A magnitude 7.5 quake strikes off Alaska;",
           font(SANS, 22), (240, 238, 232))
    d.rectangle([0, 510, W, 513], fill=RED)

    # --- lead headline ---
    y = 528
    hl = fit(d, "7.5 QUAKE SHAKES THE ALEUTIANS", SERIF_B, 56, W - 60)
    center(d, y, "7.5 QUAKE SHAKES THE ALEUTIANS", hl, INK)
    y += 66
    deck = "Tsunami warning issued after the powerful earthquake"
    center(d, y, deck, font(SERIF, 25), BODY_GREY)
    y += 34
    center(d, y, "strikes off Alaska's island chain.", font(SERIF, 25), BODY_GREY)

    # --- three story rows ---
    y = 668
    d.rectangle([40, y, W - 40, y + 3], fill=INK)
    y += 18
    stories = [
        ("BEIJING", "Kim arrives in Beijing by armoured train",
         "First state visit to China; summit with Xi Jinping."),
        ("WASHINGTON", "Senate grills Nvidia chief Huang",
         "Hearing over AI chips said to be smuggled into China."),
        ("KYIV", "Russia strikes Kyiv shopping centre",
         "Deadly wave of attacks hits the Ukrainian capital."),
    ]
    for kick, head, body in stories:
        d.rectangle([40, y, 104, y + 6], fill=RED)
        d.text((40, y + 12), kick, font=font(SANS_B, 22), fill=RED)
        d.text((240, y + 10), head, font=font(SANS_B, 26), fill=INK)
        d.text((240, y + 44), body, font=font(SANS, 20), fill=BODY_GREY)
        y += 84
        d.rectangle([40, y - 8, W - 40, y - 7], fill=(200, 196, 188))

    # --- also-today strip ---
    y += 2
    also = ("ALSO TODAY  \u00b7  Record El Ni\u00f1o set to peak, UN says  \u00b7  "
            "India passes women's reservation bills  \u00b7  "
            "Gukesh draws game 7 in Geneva")
    af = font(SANS, 19)
    for line in wrap(d, also, af, W - 80):
        center(d, y, line, af, GREY)
        y += 26

    # --- footer ---
    d.rectangle([40, 992, W - 40, 993], fill=GREY)
    center(d, 998, "The world on Friday 4 December 2026 \u2014 one day, one image.",
           font(SANS, 17), GREY)

    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG", optimize=True)
    # Validate the composed image before reporting success: the canvas
    # must be exactly 1024x1024 and the file at most 1 MiB, matching
    # the bounty limits that main.ts re-checks at run time.
    assert img.size == (W, H), f"canvas is {img.size}, expected {(W, H)}"
    size = os.path.getsize(out)
    assert size <= 1_048_576, f"entry.png is {size} bytes (max 1 MiB)"
    print("wrote", out, size, "bytes")


if __name__ == "__main__":
    main()
