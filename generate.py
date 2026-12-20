#!/usr/bin/env python3
"""Draw the animated SVG cards used by README.md.

Edit profile.json, then run:  python generate.py
Every file in assets/ is regenerated from scratch.

No third-party dependencies. Animations are plain SVG (SMIL + CSS), which
GitHub renders inside <img> tags without running any JavaScript.
"""
from __future__ import annotations

import datetime as dt
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"

FONT = "ui-sans-serif, system-ui, -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'Cascadia Code', Consolas, 'Liberation Mono', monospace"

BG = "#0b1220"
PANEL = "#0f1620"
BORDER = "#30363d"
TRACK = "#21262d"
TEXT = "#ffffff"
MUTED = "#8b949e"
SOFT = "#9fb0c5"
GREEN = "#7ee787"
BLUE = "#4493f8"


def esc(s: object) -> str:
    return html.escape(str(s), quote=True)


def ease(dur: str, begin: str) -> str:
    """Standard SMIL attributes for a smooth ease-out animation."""
    return (
        f'dur="{dur}" begin="{begin}" fill="freeze" calcMode="spline" '
        f'keyTimes="0;1" keySplines="0.2 0.85 0.15 1"'
    )


def hero_svg(p: dict) -> str:
    name = esc(p["name"])
    role = esc(p["role"])
    tagline = esc(p["tagline"])
    status = esc(p["status"])
    line = f'{p["role"]} — {p["tagline"]}'
    stamp = dt.date.today().strftime("updated %d %b %Y")

    # Rough width estimate so the pill hugs its text on any font.
    pill_w = 44 + int(len(p["status"]) * 7.1)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="240" viewBox="0 0 1000 240" role="img" aria-label="{name} — {esc(line)}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#0b1220"/>
      <stop offset=".5" stop-color="#101a2e"/>
      <stop offset="1" stop-color="#0b1220"/>
    </linearGradient>
    <linearGradient id="grad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{GREEN}"/>
      <stop offset="1" stop-color="{BLUE}"/>
    </linearGradient>
    <radialGradient id="glowA" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="{GREEN}" stop-opacity=".16"/>
      <stop offset="1" stop-color="{GREEN}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowB" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="{BLUE}" stop-opacity=".18"/>
      <stop offset="1" stop-color="{BLUE}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="dots" width="26" height="26" patternUnits="userSpaceOnUse">
      <circle cx="1.4" cy="1.4" r="1.4" fill="{BORDER}"/>
    </pattern>
    <clipPath id="frame">
      <rect width="1000" height="240" rx="18"/>
    </clipPath>
    <clipPath id="reveal">
      <rect x="0" y="0" width="0" height="240">
        <animate attributeName="width" from="0" to="1000" {ease("1.4s", "0.15s")}/>
      </rect>
    </clipPath>
  </defs>

  <style>
    .dot {{ animation: pulse 2.2s ease-in-out infinite; }}
    @keyframes pulse {{ 0%,100% {{ opacity: 1 }} 50% {{ opacity: .25 }} }}
  </style>

  <g clip-path="url(#frame)">
    <rect width="1000" height="240" fill="url(#bg)"/>
    <rect width="1000" height="240" fill="url(#dots)" opacity=".45"/>
    <circle cx="860" cy="40" r="210" fill="url(#glowA)"/>
    <circle cx="120" cy="230" r="210" fill="url(#glowB)"/>

    <g clip-path="url(#reveal)">
      <text x="56" y="106" font-family="{FONT}" font-size="56" font-weight="700" letter-spacing="-0.5" fill="{TEXT}">{name}</text>
      <text x="56" y="146" font-family="{FONT}" font-size="19" fill="{SOFT}">{esc(line)}</text>
    </g>

    <g opacity="0">
      <animate attributeName="opacity" from="0" to="1" dur="0.7s" begin="1.35s" fill="freeze"/>
      <rect x="56" y="170" width="{pill_w}" height="32" rx="16" fill="rgba(126,231,135,.10)" stroke="rgba(126,231,135,.45)"/>
      <circle class="dot" cx="78" cy="186" r="4" fill="{GREEN}"/>
      <text x="92" y="191" font-family="{FONT}" font-size="13" fill="{GREEN}">{status}</text>
    </g>

    <text x="944" y="44" text-anchor="end" font-family="{MONO}" font-size="12" fill="#4d5b6e">{esc(stamp)}</text>

    <rect x="0" y="232" width="0" height="8" fill="url(#grad)">
      <animate attributeName="width" from="0" to="1000" {ease("1.3s", "0.3s")}/>
    </rect>
  </g>
  <rect x="0.75" y="0.75" width="998.5" height="238.5" rx="17.25" fill="none" stroke="{BORDER}" stroke-width="1.5"/>
</svg>
'''


def bar_card_svg(card: dict) -> str:
    label = esc(card["label"])
    value = esc(card["value"])
    unit = esc(card.get("unit", ""))
    note = esc(card.get("note", ""))
    bar = max(0.0, min(1.0, float(card.get("bar", 0))))
    fill_w = round(296 * bar, 1)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="340" height="138" viewBox="0 0 340 138" role="img" aria-label="{label}: {value} {unit}">
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{GREEN}"/>
      <stop offset="1" stop-color="{BLUE}"/>
    </linearGradient>
  </defs>
  <rect x="0.75" y="0.75" width="338.5" height="136.5" rx="14" fill="{PANEL}" stroke="{BORDER}" stroke-width="1.5"/>
  <text x="22" y="35" font-family="{FONT}" font-size="11.5" font-weight="600" letter-spacing="1.3" fill="{MUTED}">{label.upper()}</text>
  <text x="22" y="80" font-family="{FONT}" font-size="34" font-weight="700" fill="{TEXT}">{value}<tspan dx="10" font-size="13.5" font-weight="400" fill="{MUTED}">{unit}</tspan></text>
  <rect x="22" y="97" width="296" height="6" rx="3" fill="{TRACK}"/>
  <rect x="22" y="97" width="0" height="6" rx="3" fill="url(#g)">
    <animate attributeName="width" from="0" to="{fill_w}" {ease("1.2s", "0.35s")}/>
  </rect>
  <text x="22" y="123" font-family="{FONT}" font-size="12" fill="{MUTED}">{note}</text>
</svg>
'''


def langs_card_svg(card: dict) -> str:
    label = esc(card["label"])
    top = esc(card["value"])
    share = esc(card.get("unit", ""))
    parts = card["parts"]
    total = sum(float(share_) for _, share_, _ in parts) or 1.0
    width = 296.0
    segs, legend = [], []
    x = 0.0
    lx = 22.0
    for name, share_, color in parts:
        w = width * float(share_) / total
        segs.append(f'<rect x="{x:.1f}" y="0" width="{w:.1f}" height="10" fill="{color}"/>')
        x += w
        legend.append(
            f'<circle cx="{lx + 4:.1f}" cy="127" r="3.5" fill="{color}"/>'
            f'<text x="{lx + 12:.1f}" y="131" font-family="{FONT}" font-size="11" fill="{MUTED}">'
            f'{esc(name)} {esc(share_)}%</text>'
        )
        lx += 26 + len(str(name)) * 6.4 + len(str(share_)) * 6.4

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="340" height="138" viewBox="0 0 340 138" role="img" aria-label="{label}: {top} {share}">
  <rect x="0.75" y="0.75" width="338.5" height="136.5" rx="14" fill="{PANEL}" stroke="{BORDER}" stroke-width="1.5"/>
  <text x="22" y="35" font-family="{FONT}" font-size="11.5" font-weight="600" letter-spacing="1.3" fill="{MUTED}">{label.upper()}</text>
  <text x="22" y="80" font-family="{FONT}" font-size="34" font-weight="700" fill="{TEXT}">{top}<tspan dx="10" font-size="13.5" font-weight="400" fill="{MUTED}">{share}</tspan></text>
  <g transform="translate(22, 97)">
    <g>
      <animateTransform attributeName="transform" type="scale" from="0 1" to="1 1" {ease("1.2s", "0.35s")}/>
      {''.join(segs)}
    </g>
  </g>
  {''.join(legend)}
</svg>
'''


def main() -> None:
    profile = json.loads((ROOT / "profile.json").read_text(encoding="utf-8"))
    ASSETS.mkdir(exist_ok=True)
    written = {"hero.svg": hero_svg(profile)}
    for i, card in enumerate(profile["cards"], start=1):
        name = card.get("file", f"card-{i}.svg")
        written[name] = langs_card_svg(card) if "parts" in card else bar_card_svg(card)

    for name, svg in written.items():
        (ASSETS / name).write_text(svg, encoding="utf-8")
        print(f"wrote assets/{name}")

    # Drop cards left over from earlier runs so README links never dangle.
    for old in ASSETS.glob("card-*.svg"):
        if old.name not in written:
            old.unlink()
            print(f"removed assets/{old.name}")


if __name__ == "__main__":
    main()
