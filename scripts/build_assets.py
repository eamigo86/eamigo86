"""Builds the profile README images (banner and stack, light and dark).

Usage, from this repository:
    python3 scripts/build_assets.py <path to the eamigo86.github.io repository>

The stack comes from that repository's content/skills.json and the fonts from src/fonts.
README.md is not touched: after changing the stack, update the stack image's alt text by hand.
"""

import base64
import html
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

if len(sys.argv) != 2:
    sys.exit(__doc__)

OUT = Path(__file__).resolve().parents[1] / "assets"
SITE = Path(sys.argv[1])

THEMES = {
    "dark": dict(bg="#0a1a2f", node="#0b1d36", grid="#7cc0ff", g1=".055", g2=".11",
                 line="#7cc0ff", ink="#e8f2ff", ink2="#b0c7e4", ink3="#8aa4c6", accent="#ffb547"),
    "light": dict(bg="#f3f0e7", node="#fffdf8", grid="#1f4f99", g1=".06", g2=".12",
                  line="#1f4f99", ink="#0f2242", ink2="#364d70", ink3="#536a8c", accent="#b93c0c"),
}

# Shown as nodes of the banner diagram, top to bottom.
PROJECTS = [
    "django-graphex",
    "dj-hyperview",
    "graphene-django-extras",
    "graphene-django-subscriptions",
    "cube-solver-rust",
]


def font(name, family, weight):
    data = base64.b64encode((SITE / "src/fonts" / name).read_bytes()).decode()
    return (f"@font-face{{font-family:'{family}';font-weight:{weight};"
            f"src:url(data:font/woff2;base64,{data}) format('woff2')}}")


def text(x, y, value, cls, extra=""):
    return f'<text x="{x}" y="{y}" class="{cls}" {extra}>{html.escape(value)}</text>'


def frame(width, height, t, body, label):
    css = (
        font("space-grotesk.woff2", "SG", "400 700")
        + font("jetbrains-mono.woff2", "JB", "400 600")
        + f".d{{font-family:SG,'Segoe UI',sans-serif;font-weight:700;fill:{t['ink']}}}"
        + ".m{font-family:JB,ui-monospace,Menlo,Consolas,monospace}"
        + f".ink{{fill:{t['ink']}}}.ink2{{fill:{t['ink2']}}}.ink3{{fill:{t['ink3']}}}"
        + f".ac{{fill:{t['accent']}}}"
        + f".node{{fill:{t['node']};stroke:{t['line']};stroke-width:1.5}}"
        + f".wire{{fill:none;stroke:{t['line']};stroke-width:1.5;stroke-dasharray:6 6;"
        + "animation:flow 1.6s linear infinite}"
        + "@keyframes flow{to{stroke-dashoffset:-24}}"
        + "@media (prefers-reduced-motion:reduce){.wire{animation:none}}"
    )
    marks = "".join(
        f'<path d="M{x - 8} {y}H{x + 8}M{x} {y - 8}V{y + 8}" stroke="{t["line"]}" '
        f'stroke-opacity=".6"/>'
        for x in (20, width - 20) for y in (20, height - 20)
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" '
        f'aria-label="{html.escape(label)}"><style>{css}</style><defs>'
        f'<pattern id="s" width="20" height="20" patternUnits="userSpaceOnUse">'
        f'<path d="M20 0H0V20" fill="none" stroke="{t["grid"]}" stroke-opacity="{t["g1"]}"/></pattern>'
        f'<pattern id="l" width="100" height="100" patternUnits="userSpaceOnUse">'
        f'<path d="M100 0H0V100" fill="none" stroke="{t["grid"]}" stroke-opacity="{t["g2"]}"/></pattern>'
        f'</defs><rect width="{width}" height="{height}" rx="8" fill="{t["bg"]}"/>'
        f'<rect width="{width}" height="{height}" rx="8" fill="url(#s)"/>'
        f'<rect width="{width}" height="{height}" rx="8" fill="url(#l)"/>'
        f"{marks}{body}</svg>"
    )


def banner(t):
    parts = [
        text(56, 104, "Hi, I'm", "m ac", 'font-size="26"'),
        text(56, 178, "Ernesto", "d", 'font-size="72"'),
        text(56, 252, "Pérez Amigo", "d", 'font-size="72"'),
        f'<path d="M56 280H470" stroke="{t["line"]}" stroke-opacity=".5"/>',
        text(56, 318, "Senior Backend Developer", "m ink", 'font-size="25"'),
        text(56, 354, "Python · Django · GraphQL", "m ink2", 'font-size="22"'),
        text(56, 400, "eamigo86.github.io", "m ink3", 'font-size="18"'),
        f'<rect x="826" y="34" width="342" height="372" rx="6" fill="none" '
        f'stroke="{t["line"]}" stroke-opacity=".45" stroke-dasharray="3 5"/>',
        text(842, 56, "open-source", "m ink3", 'font-size="15"'),
        '<path class="wire" d="M590 220H636"/>',
    ]
    for index, name in enumerate(PROJECTS):
        y = 68 + index * 66
        parts.append(f'<path class="wire" d="M776 220H806V{y + 24}H842"/>')
        parts.append(f'<rect class="node" x="842" y="{y}" width="310" height="48" rx="4"/>')
        parts.append(text(997, y + 30, name, "m ink", 'font-size="17" text-anchor="middle"'))
    parts += [
        '<rect class="node" x="514" y="196" width="76" height="48" rx="24"/>',
        text(552, 227, "you", "m ink", 'font-size="19" text-anchor="middle"'),
        f'<rect class="node" x="636" y="182" width="140" height="76" rx="4" '
        f'style="stroke:{t["accent"]};stroke-width:2"/>',
        text(706, 216, "api-gateway", "m ink", 'font-size="19" text-anchor="middle"'),
        text(706, 241, "eamigo86", "m ink3", 'font-size="15" text-anchor="middle"'),
    ]
    return frame(1200, 440, t, "".join(parts),
                 "Ernesto Pérez Amigo, Senior Backend Developer: Python, Django, GraphQL")


def layers():
    data = json.loads((SITE / "content/skills.json").read_text(encoding="utf-8"))

    def en(value):
        return value["en"] if isinstance(value, dict) else value

    rows = [(en(l["label"]), [en(i) for i in l["items"]], False) for l in data["layers"]]
    cross = data["crosscut"]
    rows.append((en(cross["label"]), [en(i) for i in cross["items"]], True))
    return rows


def stack(t):
    size, left, right = 20, 300, 1156
    parts = []
    y = 44
    for label, items, cross in layers():
        parts.append(f'<path d="M44 {y}H1156" stroke="{t["line"]}" stroke-opacity=".3"/>')
        y += 16
        parts.append(text(44, y + 23, label, "m ac", 'font-size="19"'))
        x = left
        for item in items:
            # JetBrains Mono is monospaced: every glyph advances 0.6 em.
            width = round(len(item) * size * 0.6) + 26
            if x + width > right:
                x, y = left, y + 44
            assert x + width <= right, f"chip does not fit: {item}"
            stroke = f' style="stroke:{t["accent"]}"' if cross else ""
            parts.append(f'<rect class="node" x="{x}" y="{y}" width="{width}" height="34" rx="4"{stroke}/>')
            parts.append(text(x + width / 2, y + 23, item, "m ink",
                              f'font-size="{size}" text-anchor="middle"'))
            x += width + 10
        y += 50
    label = "Stack. " + ". ".join(f"{name}: {', '.join(items)}" for name, items, _ in layers())
    return frame(1200, y + 30, t, "".join(parts), label)


OUT.mkdir(exist_ok=True)
for theme, tokens in THEMES.items():
    for name, svg in (("banner", banner(tokens)), ("stack", stack(tokens))):
        ET.fromstring(svg)  # fails on malformed XML
        (OUT / f"{name}-{theme}.svg").write_text(svg, encoding="utf-8")
        print(OUT / f"{name}-{theme}.svg")
