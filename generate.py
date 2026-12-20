#!/usr/bin/env python3
"""Draw the animated SVG cards used by README.md.

Edit profile.json, then run:  python generate.py
Every file in assets/ is regenerated from scratch.

Pick a palette with "theme" in profile.json (aurora | ember | acid).
Preview every palette with:  python generate.py --palettes

No third-party dependencies. Animations are plain SVG (SMIL + CSS), which
GitHub renders inside <img> tags without running any JavaScript.
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
PALETTES = ROOT.parent / "preview" / "palettes"

FONT = "ui-sans-serif, system-ui, -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'Cascadia Code', Consolas, 'Liberation Mono', monospace"

THEMES: dict[str, dict[str, str]] = {
    # neo-brutalist: cream paper, orange -> magenta -> violet, yellow pill, black borders
    "paper": {
        "bg1": "#fbf7ec", "bg2": "#f3ecd9", "bg3": "#fbf7ec",
        "panel": "#fffdf7", "border": "#1a1a1a", "track": "#e6dcc4",
        "dots": "#ddd3b8", "text": "#141414", "soft": "#3a342b", "muted": "#7a705c",
        "stamp": "#a3987f",
        "a": "#ff4d00", "b": "#e11d74", "c": "#7c3aed",
        "pill_fg": "#141414", "pill_dot": "#ff4d00",
        "pill_stroke": "#141414", "pill_fill": "#ffd84d",
    },
    # pure black, flat white type, single red accent (editorial, like the reference)
    "carbon": {
        "flat": "1",
        "bg1": "#000000", "bg2": "#000000", "bg3": "#000000",
        "panel": "#0b0b0d", "border": "#2a2a30", "track": "#1b1b1f",
        "dots": "#1f1f24", "text": "#ffffff", "soft": "#c4c4cc", "muted": "#8b8b96",
        "stamp": "#5b5b66",
        "a": "#ff3b30", "b": "#ff3b30", "c": "#ff3b30",
        "pill_fg": "#d9d9d9", "pill_dot": "#ff3b30",
        "pill_stroke": "#2e2e30", "pill_fill": "transparent",
    },
    # muted lavender / violet, Linear-Rayscast energy
    "haze": {
        "bg1": "#07060c", "bg2": "#110d20", "bg3": "#07060c",
        "panel": "#0c0a15", "border": "#211c33", "track": "#171327",
        "dots": "#1a1630", "text": "#f6f4ff", "soft": "#b7b0d6", "muted": "#7f789e",
        "stamp": "#5a5478",
        "a": "#8b7cf6", "b": "#c084fc", "c": "#f0abfc",
        "pill_fg": "#d8ccff", "pill_dot": "#a78bfa",
        "pill_stroke": "rgba(167,139,250,.5)", "pill_fill": "rgba(167,139,250,.10)",
    },
    # black + gold + amber
    "gold": {
        "bg1": "#0a0805", "bg2": "#18130a", "bg3": "#0a0805",
        "panel": "#12100a", "border": "#3a3120", "track": "#241e12",
        "dots": "#2a2416", "text": "#fff8e7", "soft": "#ead9b0", "muted": "#a8976f",
        "stamp": "#6f6248",
        "a": "#f5c451", "b": "#ff8a3d", "c": "#fff1b8",
        "pill_fg": "#f5c451", "pill_dot": "#f5c451",
        "pill_stroke": "rgba(245,196,81,.5)", "pill_fill": "rgba(245,196,81,.10)",
    },
    # light pastel: pink paper, hot pink -> violet -> orange
    "candy": {
        "bg1": "#fff0f6", "bg2": "#ffe3f0", "bg3": "#fff0f6",
        "panel": "#ffffff", "border": "#ffc2dd", "track": "#ffe0ee",
        "dots": "#ffd3e6", "text": "#2a1220", "soft": "#6b3a52", "muted": "#a06c86",
        "stamp": "#c79ab0",
        "a": "#ff3d8b", "b": "#a855f7", "c": "#ff8a3d",
        "pill_fg": "#a0205c", "pill_dot": "#ff3d8b",
        "pill_stroke": "rgba(255,61,139,.45)", "pill_fill": "rgba(255,61,139,.10)",
    },
    # editorial crimson: flat near-black, white heavy type, one red accent, hairlines
    "crimson": {
        "flat": "1",
        "bg1": "#0e0e0e", "bg2": "#0e0e0e", "bg3": "#0e0e0e",
        "panel": "#141414", "border": "#272727", "track": "#222222",
        "dots": "#1c1c1c", "text": "#f5f5f5", "soft": "#a3a3a3", "muted": "#7c7c7c",
        "stamp": "#5c5c5c",
        "a": "#e5251a", "b": "#e5251a", "c": "#e5251a",
        "pill_fg": "#d9d9d9", "pill_dot": "#e5251a",
        "pill_stroke": "#2e2e2e", "pill_fill": "transparent",
    },
    # vaporwave: neon pink -> purple -> cyan on deep violet
    "vapor": {
        "bg1": "#0e0518", "bg2": "#200d3c", "bg3": "#0e0518",
        "panel": "#150a26", "border": "#3a2260", "track": "#241441",
        "dots": "#2c1a4d", "text": "#ffffff", "soft": "#d9c2ff", "muted": "#9d86c4",
        "stamp": "#6f5a99",
        "a": "#ff71ce", "b": "#b967ff", "c": "#01cdfe",
        "pill_fg": "#ff9ad9", "pill_dot": "#ff71ce",
        "pill_stroke": "rgba(255,113,206,.55)", "pill_fill": "rgba(255,113,206,.12)",
    },
}


def esc(s: object) -> str:
    return html.escape(str(s), quote=True)


def ease(dur: str, begin: str) -> str:
    """Standard SMIL attributes for a smooth ease-out animation."""
    return (
        f'dur="{dur}" begin="{begin}" fill="freeze" calcMode="spline" '
        f'keyTimes="0;1" keySplines="0.2 0.85 0.15 1"'
    )


def hero_flat_svg(p: dict, t: dict[str, str]) -> str:
    """Flat editorial hero: solid background, heavy white type, one red accent."""
    name = esc(p["name"])
    status = esc(p["status"])
    line = f'{p["role"]} — {p["tagline"]}'
    stamp = dt.date.today().strftime("updated %d %b %Y")

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="240" viewBox="0 0 1000 240" role="img" aria-label="{name} — {esc(line)}">
  <defs>
    <clipPath id="frame">
      <rect width="1000" height="240" rx="14"/>
    </clipPath>
    <clipPath id="reveal">
      <rect x="0" y="0" width="0" height="240">
        <animate attributeName="width" from="0" to="1000" {ease("1.2s", "0.1s")}/>
      </rect>
    </clipPath>
  </defs>

  <style>
    .dot {{ animation: pulse 2.2s ease-in-out infinite; }}
    @keyframes pulse {{ 0%,100% {{ opacity: 1 }} 50% {{ opacity: .35 }} }}
  </style>

  <g clip-path="url(#frame)">
    <rect width="1000" height="240" fill="{t["bg1"]}"/>

    <g clip-path="url(#reveal)">
      <text x="56" y="112" font-family="{FONT}" font-size="62" font-weight="800" letter-spacing="-1.6" fill="{t["text"]}">{name}<tspan fill="{t["a"]}">.</tspan></text>
      <text x="56" y="152" font-family="{FONT}" font-size="19" font-weight="300" fill="{t["soft"]}">{esc(line)}</text>
    </g>

    <g opacity="0">
      <animate attributeName="opacity" from="0" to="1" dur="0.6s" begin="1.1s" fill="freeze"/>
      <rect class="dot" x="56" y="178" width="9" height="9" fill="{t["a"]}"/>
      <text x="78" y="188" font-family="{FONT}" font-size="13.5" letter-spacing="0.2" fill="{t["pill_fg"]}">{status}</text>
    </g>

    <text x="944" y="42" text-anchor="end" font-family="{MONO}" font-size="11.5" fill="{t["stamp"]}">{esc(stamp)}</text>

    <rect x="0" y="236" width="0" height="4" fill="{t["a"]}">
      <animate attributeName="width" from="0" to="1000" {ease("1.2s", "0.3s")}/>
    </rect>
  </g>
  <rect x="0.5" y="0.5" width="999" height="239" rx="13.5" fill="none" stroke="{t["border"]}" stroke-width="1"/>
</svg>
'''


def hero_svg(p: dict, t: dict[str, str]) -> str:
    if t.get("flat"):
        return hero_flat_svg(p, t)
    name = esc(p["name"])
    status = esc(p["status"])
    line = f'{p["role"]} — {p["tagline"]}'
    stamp = dt.date.today().strftime("updated %d %b %Y")

    # Rough width estimate so the pill hugs its text on any font.
    pill_w = 44 + int(len(p["status"]) * 7.1)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="240" viewBox="0 0 1000 240" role="img" aria-label="{name} — {esc(line)}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{t["bg1"]}"/>
      <stop offset=".5" stop-color="{t["bg2"]}"/>
      <stop offset="1" stop-color="{t["bg3"]}"/>
    </linearGradient>
    <linearGradient id="nameGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{t["a"]}"/>
      <stop offset=".55" stop-color="{t["b"]}"/>
      <stop offset="1" stop-color="{t["c"]}"/>
    </linearGradient>
    <linearGradient id="barGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{t["a"]}"/>
      <stop offset=".5" stop-color="{t["b"]}"/>
      <stop offset="1" stop-color="{t["c"]}"/>
    </linearGradient>
    <radialGradient id="glowA" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="{t["a"]}" stop-opacity=".42"/>
      <stop offset="1" stop-color="{t["a"]}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowB" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="{t["b"]}" stop-opacity=".40"/>
      <stop offset="1" stop-color="{t["b"]}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowC" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="{t["c"]}" stop-opacity=".22"/>
      <stop offset="1" stop-color="{t["c"]}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="dots" width="26" height="26" patternUnits="userSpaceOnUse">
      <circle cx="1.4" cy="1.4" r="1.4" fill="{t["dots"]}"/>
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
    <rect width="1000" height="240" fill="url(#dots)" opacity=".5"/>

    <circle cx="850" cy="30" r="250" fill="url(#glowA)">
      <animate attributeName="cx" values="850;770;850" dur="9s" repeatCount="indefinite"/>
      <animate attributeName="cy" values="30;80;30" dur="11s" repeatCount="indefinite"/>
    </circle>
    <circle cx="110" cy="240" r="250" fill="url(#glowB)">
      <animate attributeName="cx" values="110;200;110" dur="12s" repeatCount="indefinite"/>
      <animate attributeName="cy" values="240;200;240" dur="10s" repeatCount="indefinite"/>
    </circle>
    <circle cx="520" cy="120" r="190" fill="url(#glowC)">
      <animate attributeName="cx" values="520;600;520" dur="14s" repeatCount="indefinite"/>
    </circle>

    <!-- one-off light sweep -->
    <g transform="skewX(-18)">
      <rect x="-320" y="0" width="150" height="240" fill="#ffffff" opacity=".08">
        <animate attributeName="x" from="-320" to="1400" dur="1.5s" begin="0.5s" fill="freeze"/>
      </rect>
    </g>

    <g clip-path="url(#reveal)">
      <text x="56" y="106" font-family="{FONT}" font-size="58" font-weight="800" letter-spacing="-0.8" fill="url(#nameGrad)">{name}</text>
      <text x="56" y="147" font-family="{FONT}" font-size="19" fill="{t["soft"]}">{esc(line)}</text>
    </g>

    <g opacity="0">
      <animate attributeName="opacity" from="0" to="1" dur="0.7s" begin="1.35s" fill="freeze"/>
      <rect x="56" y="171" width="{pill_w}" height="32" rx="16" fill="{t["pill_fill"]}" stroke="{t["pill_stroke"]}"/>
      <circle class="dot" cx="78" cy="187" r="4" fill="{t["pill_dot"]}"/>
      <text x="92" y="192" font-family="{FONT}" font-size="13" fill="{t["pill_fg"]}">{status}</text>
    </g>

    <text x="944" y="44" text-anchor="end" font-family="{MONO}" font-size="12" fill="{t["stamp"]}">{esc(stamp)}</text>

    <rect x="0" y="232" width="0" height="8" fill="url(#barGrad)">
      <animate attributeName="width" from="0" to="1000" {ease("1.3s", "0.3s")}/>
    </rect>
    <rect x="-220" y="232" width="220" height="8" fill="#ffffff" opacity=".55">
      <animate attributeName="x" values="-220;1000" dur="2.6s" begin="1.7s" repeatCount="indefinite"/>
    </rect>
  </g>
  <rect x="0.75" y="0.75" width="998.5" height="238.5" rx="17.25" fill="none" stroke="{t["border"]}" stroke-width="1.5"/>
</svg>
'''


def bar_card_svg(card: dict, t: dict[str, str], grad: tuple[str, str]) -> str:
    label = esc(card["label"])
    value = esc(card["value"])
    unit = esc(card.get("unit", ""))
    note = esc(card.get("note", ""))
    bar = max(0.0, min(1.0, float(card.get("bar", 0))))
    fill_w = round(296 * bar, 1)
    g1, g2 = t[grad[0]], t[grad[1]]
    flat = bool(t.get("flat"))
    bar_fill = t["a"] if flat else "url(#g)"
    label_fill = t["muted"] if flat else g1
    corner = "" if flat else f'<circle cx="312" cy="10" r="110" fill="url(#corner)"/>'
    grad_def = "" if flat else f'''
    <linearGradient id="g" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{g1}"/>
      <stop offset="1" stop-color="{g2}"/>
    </linearGradient>'''

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="340" height="138" viewBox="0 0 340 138" role="img" aria-label="{label}: {value} {unit}">
  <defs>{grad_def}
    <radialGradient id="corner" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="{g1}" stop-opacity=".30"/>
      <stop offset="1" stop-color="{g1}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect x="0.75" y="0.75" width="338.5" height="136.5" rx="12" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="1.5"/>
  {corner}
  <text x="22" y="35" font-family="{FONT}" font-size="11.5" font-weight="700" letter-spacing="1.4" fill="{label_fill}">{label.upper()}</text>
  <text x="22" y="80" font-family="{FONT}" font-size="34" font-weight="700" fill="{t["text"]}">{value}<tspan dx="10" font-size="13.5" font-weight="400" fill="{t["muted"]}">{unit}</tspan></text>
  <rect x="22" y="97" width="296" height="5" rx="0" fill="{t["track"]}"/>
  <rect x="22" y="97" width="0" height="5" rx="0" fill="{bar_fill}">
    <animate attributeName="width" from="0" to="{fill_w}" {ease("1.2s", "0.35s")}/>
  </rect>
  <text x="22" y="123" font-family="{FONT}" font-size="12" fill="{t["muted"]}">{note}</text>
</svg>
'''


def langs_card_svg(card: dict, t: dict[str, str]) -> str:
    """Stacked-bar card. Only used if a card in profile.json defines "parts"."""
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
            f'<text x="{lx + 12:.1f}" y="131" font-family="{FONT}" font-size="11" fill="{t["muted"]}">'
            f'{esc(name)} {esc(share_)}%</text>'
        )
        lx += 26 + len(str(name)) * 6.4 + len(str(share_)) * 6.4

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="340" height="138" viewBox="0 0 340 138" role="img" aria-label="{label}: {top} {share}">
  <rect x="0.75" y="0.75" width="338.5" height="136.5" rx="14" fill="{t["panel"]}" stroke="{t["border"]}" stroke-width="1.5"/>
  <text x="22" y="35" font-family="{FONT}" font-size="11.5" font-weight="700" letter-spacing="1.4" fill="{t["a"]}">{label.upper()}</text>
  <text x="22" y="80" font-family="{FONT}" font-size="34" font-weight="700" fill="{t["text"]}">{top}<tspan dx="10" font-size="13.5" font-weight="400" fill="{t["muted"]}">{share}</tspan></text>
  <g transform="translate(22, 97)">
    <g>
      <animateTransform attributeName="transform" type="scale" from="0 1" to="1 1" {ease("1.2s", "0.35s")}/>
      {''.join(segs)}
    </g>
  </g>
  {''.join(legend)}
</svg>
'''


def cover_svgs(t: dict[str, str]) -> dict[str, str]:
    """Flat red editorial cover tiles for the Selected work boxes."""
    red, ink, cream = t["a"], "#0e0e0e", "#f4efe6"

    aether = f'''<svg xmlns="http://www.w3.org/2000/svg" width="400" height="300" viewBox="0 0 400 300" role="img" aria-label="Aether cover">
  <defs><clipPath id="c"><rect width="400" height="300"/></clipPath></defs>
  <g clip-path="url(#c)">
    <rect width="400" height="300" fill="{red}"/>
    <path d="M-30 228 C 40 228 60 78 132 78 C 204 78 204 228 274 228 C 334 228 352 122 432 122" fill="none" stroke="{cream}" stroke-width="28" stroke-linecap="round"/>
    <path d="M-30 262 C 56 262 76 112 148 112 C 214 112 220 252 290 252" fill="none" stroke="{ink}" stroke-width="5" stroke-linecap="round"/>
    <circle cx="132" cy="78" r="15" fill="{ink}"/>
    <circle cx="132" cy="78" r="5.5" fill="{cream}"/>
    <rect x="306" y="34" width="22" height="22" fill="{ink}" transform="rotate(18 317 45)"/>
    <circle cx="56" cy="58" r="7" fill="{ink}"/>
    <circle cx="356" cy="206" r="9" fill="{cream}"/>
  </g>
</svg>
'''

    chat = f'''<svg xmlns="http://www.w3.org/2000/svg" width="400" height="300" viewBox="0 0 400 300" role="img" aria-label="Local LLM Chat cover">
  <defs><clipPath id="c"><rect width="400" height="300"/></clipPath></defs>
  <g clip-path="url(#c)">
    <rect width="400" height="300" fill="{red}"/>
    <path d="M70 176 L70 212 L108 180 Z" fill="{ink}"/>
    <rect x="52" y="62" width="216" height="118" rx="28" fill="{ink}"/>
    <rect x="80" y="94" width="136" height="11" rx="5.5" fill="{cream}"/>
    <rect x="80" y="118" width="92" height="11" rx="5.5" fill="{cream}"/>
    <rect x="80" y="142" width="116" height="11" rx="5.5" fill="{cream}"/>
    <path d="M322 190 L342 210 L344 184 Z" fill="{cream}"/>
    <rect x="204" y="170" width="142" height="70" rx="24" fill="{cream}"/>
    <rect x="228" y="192" width="86" height="10" rx="5" fill="{ink}"/>
    <rect x="228" y="210" width="54" height="10" rx="5" fill="{ink}"/>
    <circle cx="330" cy="66" r="10" fill="{cream}"/>
    <circle cx="66" cy="248" r="6" fill="{ink}"/>
  </g>
</svg>
'''

    orbit = f'''<svg xmlns="http://www.w3.org/2000/svg" width="400" height="300" viewBox="0 0 400 300" role="img" aria-label="Orbit cover">
  <defs><clipPath id="c"><rect width="400" height="300"/></clipPath></defs>
  <g clip-path="url(#c)">
    <rect width="400" height="300" fill="{red}"/>
    <g transform="rotate(-24 200 150)"><ellipse cx="200" cy="150" rx="156" ry="56" fill="none" stroke="{cream}" stroke-width="5"/></g>
    <g transform="rotate(30 200 150)"><ellipse cx="200" cy="150" rx="128" ry="44" fill="none" stroke="{ink}" stroke-width="4"/></g>
    <circle cx="200" cy="150" r="24" fill="{ink}"/>
    <circle cx="200" cy="150" r="8" fill="{cream}"/>
    <circle cx="72" cy="104" r="10" fill="{ink}"/>
    <circle cx="322" cy="200" r="11" fill="{cream}"/>
    <circle cx="318" cy="86" r="6" fill="{ink}"/>
    <rect x="52" y="242" width="18" height="18" fill="{cream}" transform="rotate(18 61 251)"/>
  </g>
</svg>
'''

    return {"cover-aether.svg": aether, "cover-chat.svg": chat, "cover-orbit.svg": orbit}


GRADS = [("a", "b"), ("b", "c"), ("c", "a")]


def build_all(profile: dict, theme_name: str) -> dict[str, str]:
    t = THEMES[theme_name]
    out = {"hero.svg": hero_svg(profile, t)}
    for i, card in enumerate(profile["cards"]):
        name = card.get("file", f"card-{i + 1}.svg")
        if "parts" in card:
            out[name] = langs_card_svg(card, t)
        else:
            out[name] = bar_card_svg(card, t, GRADS[i % len(GRADS)])
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--palettes", action="store_true", help="also render every theme into preview/palettes/")
    args = ap.parse_args()

    profile = json.loads((ROOT / "profile.json").read_text(encoding="utf-8"))
    theme_name = profile.get("theme", "aurora")
    if theme_name not in THEMES:
        raise SystemExit(f"Unknown theme '{theme_name}'. Choose from: {', '.join(THEMES)}")

    ASSETS.mkdir(exist_ok=True)
    written = build_all(profile, theme_name)
    written.update(cover_svgs(THEMES[theme_name]))
    for name, svg in written.items():
        (ASSETS / name).write_text(svg, encoding="utf-8")
        print(f"wrote assets/{name}  [{theme_name}]")

    # Drop cards left over from earlier runs so README links never dangle.
    for old in ASSETS.glob("card-*.svg"):
        if old.name not in written:
            old.unlink()
            print(f"removed assets/{old.name}")

    if args.palettes:
        PALETTES.mkdir(parents=True, exist_ok=True)
        for old in PALETTES.glob("*.svg"):
            old.unlink()
        for name in THEMES:
            files = build_all(profile, name)
            files.update(cover_svgs(THEMES[name]))
            for fname, svg in files.items():
                (PALETTES / f"{name}-{fname}").write_text(svg, encoding="utf-8")
        print(f"wrote palettes for: {', '.join(THEMES)} -> {PALETTES}")


if __name__ == "__main__":
    main()
