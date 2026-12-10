"""sheet: an HTML contact sheet that shows every picture at 1x on a floor tint and at 2x on white. Pure and
deterministic: no dates, sorted by name."""
from __future__ import annotations

from dataclasses import dataclass
from typing import List
from urllib.parse import quote

from .markup import escape


@dataclass(frozen=True)
class Card:
    src: str  # path relative to the sheet
    name: str
    width: float
    height: float
    note: str  # a problem reading the file, or ''


PAGE = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
body {{ margin: 24px; font: 14px/1.4 system-ui, sans-serif; color: #1d2430; background: #f6f7f9; }}
h1 {{ font-size: 18px; margin: 0 0 16px; }}
.grid {{ display: flex; flex-wrap: wrap; gap: 16px; align-items: flex-start; }}
figure {{ margin: 0; padding: 12px; background: #fff; border-radius: 8px; box-shadow: 0 1px 2px #0002; }}
.pair {{ display: flex; gap: 12px; align-items: flex-end; }}
.x1 {{ background: #e4e7ec; padding: 8px; border-radius: 4px; }}
.x2 {{ background: #fff; padding: 8px; outline: 1px dashed #d3d7de; }}
figcaption {{ margin-top: 8px; }}
small {{ color: #5b6472; }}
.note {{ color: #a12a2a; }}
</style>
</head>
<body>
<h1>{title} <small>({count} pictures, 1x on the floor tint, 2x on white)</small></h1>
<div class="grid">
{cards}
</div>
</body>
</html>
'''
CARD = ('<figure><div class="pair"><div class="x1"><img src="{src}" width="{w}" height="{h}" alt=""></div>'
        '<div class="x2"><img src="{src}" width="{w2}" height="{h2}" alt=""></div></div>'
        '<figcaption>{name} <small>{w}&times;{h}</small>{note}</figcaption></figure>')


def render(title: str, cards: List[Card]) -> str:
    rows = []
    for card in sorted(cards, key=lambda item: item.name):
        rows.append(CARD.format(src=escape(quote(card.src)), name=escape(card.name), w=_n(card.width),
                                h=_n(card.height), w2=_n(card.width * 2), h2=_n(card.height * 2),
                                note=' <span class="note">{}</span>'.format(escape(card.note)) if card.note else ''))
    return PAGE.format(title=escape(title), count=len(cards), cards='\n'.join(rows))


def _n(value: float) -> str:
    return '{:g}'.format(value)
