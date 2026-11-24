"""Mise en forme minimale et sûre des textes longs saisis dans l'administration.

Tout est échappé ; seules ces conventions sont reconnues :
- ligne vide = nouveau paragraphe ;
- « ## Titre » = intertitre ;
- lignes commençant par « - » = liste ;
- **texte** = gras.
Volontairement sans HTML libre : aucune injection de script possible.
"""
import re

from django.utils.html import escape
from django.utils.safestring import mark_safe

_BOLD = re.compile(r"\*\*(.+?)\*\*")


def _inline(text):
    return _BOLD.sub(r"<strong>\1</strong>", escape(text))


def render(text):
    if not text:
        return ""
    out = []
    for block in re.split(r"\n\s*\n", text.strip().replace("\r\n", "\n")):
        lines = [l.rstrip() for l in block.split("\n") if l.strip()]
        if not lines:
            continue
        if lines[0].startswith("## "):
            out.append(f"<h2>{_inline(lines[0][3:].strip())}</h2>")
            lines = lines[1:]
            if not lines:
                continue
        if all(l.lstrip().startswith("- ") for l in lines):
            items = "".join(f"<li>{_inline(l.lstrip()[2:])}</li>" for l in lines)
            out.append(f"<ul>{items}</ul>")
        else:
            out.append("<p>" + "<br>".join(_inline(l) for l in lines) + "</p>")
    return mark_safe("\n".join(out))
