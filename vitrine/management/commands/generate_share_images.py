"""Génère static/img/share/<thème>-<langue>.png (1200×630) aux couleurs de la charte."""
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from PIL import Image, ImageDraw, ImageFont

from vitrine.i18n import LANGUAGES
from vitrine.share import THEMES
from vitrine.texts import get_text

W, H = 1200, 630
BLUE, BLUE_DARK, GREEN, GREEN_DARK = (0, 115, 198), (0, 90, 156), (43, 182, 115), (22, 114, 74)
GRAY, MUTED, BG, WHITE = (51, 51, 51), (90, 96, 104), (243, 243, 243), (255, 255, 255)
BASE = Path(settings.BASE_DIR)


def font(weight, size):
    return ImageFont.truetype(str(BASE / "content" / "fonts" / f"Poppins-{weight}.ttf"), size)


def wrap(draw, text, fnt, width):
    lines, line = [], ""
    for word in text.split():
        test = f"{line} {word}".strip()
        if draw.textlength(test, font=fnt) <= width:
            line = test
        else:
            lines.append(line)
            line = word
    lines.append(line)
    return lines


def render(eyebrow, title, accent):
    img = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(img)
    # Bandes diagonales de la planche d'identité (à droite)
    d.polygon([(880, 0), (W, 0), (W, H), (700, H)], fill=(227, 240, 250))
    d.polygon([(1010, 0), (W, 0), (W, H), (880, H)], fill=BLUE)
    d.polygon([(1110, 0), (W, 0), (W, H), (1010, H)], fill=GREEN)
    # Logo d'origine, sans retouche
    logo = Image.open(BASE / "static" / "img" / "logo-full.png").convert("RGBA")
    logo = logo.resize((260, int(logo.height * 260 / logo.width)), Image.LANCZOS)
    img.paste(logo, (72, 60), logo)
    # Sur-titre
    y = 210
    d.text((72, y), eyebrow.upper(), font=font("Bold", 22), fill=BLUE_DARK if accent == "blue" else GREEN_DARK)
    # Titre (taille adaptée à la longueur)
    for size in (60, 54, 48, 42, 38):
        f = font("Bold", size)
        lines = wrap(d, title, f, 720)
        if len(lines) <= 4:
            break
    y += 46
    for line in lines:
        d.text((72, y), line, font=f, fill=GRAY)
        y += int(size * 1.18)
    d.rectangle([72, y + 30, 72 + 96, y + 38], fill=BLUE if accent == "blue" else GREEN)
    # Signature
    sig, x = "MOBILITY MADE SMART", 72
    sf = font("Regular", 22)
    for ch in sig:
        d.text((x, H - 72), ch, font=sf, fill=MUTED)
        x += d.textlength(ch, font=sf) + 6
    return img


class Command(BaseCommand):
    help = "Génère les images de partage des réseaux sociaux (Open Graph)."

    def handle(self, *args, **opts):
        out = BASE / "static" / "img" / "share"
        out.mkdir(parents=True, exist_ok=True)
        n = 0
        for theme, (eyebrow_key, title_keys, accent) in THEMES.items():
            for lang in LANGUAGES:
                title = " ".join(get_text(k, lang) for k in title_keys)
                img = render(get_text(eyebrow_key, lang), title, accent)
                img.quantize(colors=128, method=Image.Quantize.MEDIANCUT).save(out / f"{theme}-{lang}.png", "PNG", optimize=True)
                n += 1
        self.stdout.write(f"{n} images générées dans {out}")
