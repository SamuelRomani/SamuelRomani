"""Header animado: nome, frases digitadas no terminal e uma grade que pulsa."""
import random

from theme import FONT, MONO, esc

W, H = 1000, 240


def _slot_times(i, n, cycle):
    """keyTimes/values de uma frase i que digita, segura e apaga dentro do seu slot."""
    slot = cycle / n
    t0 = i * slot
    # (tempo, largura visível 0..1, cursor visível)
    pts = [
        (0, 0, 0),
        (t0, 0, 1),
        (t0 + slot * 0.40, 1, 1),  # terminou de digitar
        (t0 + slot * 0.85, 1, 1),  # segura
        (t0 + slot * 0.95, 0, 0),  # apaga
        (cycle, 0, 0),
    ]
    # Remove tempos repetidos (i = 0 começa em 0).
    clean = []
    for p in pts:
        if clean and abs(clean[-1][0] - p[0]) < 1e-9:
            clean[-1] = p
        else:
            clean.append(p)
    key_times = ";".join(f"{p[0] / cycle:.4f}" for p in clean)
    return key_times, [p[1] for p in clean], ";".join(str(p[2]) for p in clean)


def render(cfg, t):
    name = cfg["name"]
    role = cfg["role"]
    lines = cfg["taglines"]
    cycle = 4.5 * len(lines)
    fs = 19
    char_w = fs * 0.6
    tx, ty = 64, 178

    phrases = []
    for i, line in enumerate(lines):
        width = len(line) * char_w + 4
        key_times, vals, vis = _slot_times(i, len(lines), cycle)
        w_vals = ";".join(f"{v * width:.1f}" for v in vals)
        x_vals = ";".join(f"{tx + 22 + v * width:.1f}" for v in vals)
        phrases.append(f"""
    <clipPath id="type{i}"><rect x="{tx + 22}" y="{ty - 22}" height="30" width="0">
      <animate attributeName="width" dur="{cycle}s" repeatCount="indefinite" keyTimes="{key_times}" values="{w_vals}" calcMode="linear"/>
    </rect></clipPath>
    <text x="{tx + 22}" y="{ty}" clip-path="url(#type{i})" font-family="{MONO}" font-size="{fs}" fill="{t['text']}">{esc(line)}</text>
    <rect y="{ty - 17}" width="10" height="21" fill="{t['accent']}" opacity="0">
      <animate attributeName="x" dur="{cycle}s" repeatCount="indefinite" keyTimes="{key_times}" values="{x_vals}"/>
      <animate attributeName="opacity" dur="{cycle}s" repeatCount="indefinite" keyTimes="{key_times}" values="{vis}" calcMode="discrete"/>
    </rect>""")

    # Grade de quadradinhos à direita, lembrando o gráfico de contribuições.
    rng = random.Random(7)
    cells = []
    cols, rows, size, gap = 13, 7, 14, 5
    gx = W - 64 - cols * (size + gap) + gap
    gy = (H - rows * (size + gap) + gap) / 2
    levels = t["levels"]
    for c in range(cols):
        for r in range(rows):
            lvl = rng.choices(range(5), weights=[3, 2, 2, 1.5, 1])[0]
            delay = (c * 0.12 + r * 0.05) % 3
            # As colunas da direita ficam mais fortes, como se fossem as semanas recentes.
            fade = 0.35 + 0.65 * (c / (cols - 1))
            cells.append(
                f'<rect x="{gx + c * (size + gap)}" y="{gy + r * (size + gap):.1f}" width="{size}" height="{size}" rx="3" '
                f'fill="{levels[lvl]}" opacity="{fade:.2f}" class="cell" style="animation-delay:{delay:.2f}s"/>'
            )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(name)}: {esc(role)}">
  <title>{esc(name)}</title>
  <style>
    .fade {{ opacity: 0; animation: fadeUp .9s ease-out forwards; }}
    .d1 {{ animation-delay: .15s; }} .d2 {{ animation-delay: .45s; }} .d3 {{ animation-delay: .75s; }}
    @keyframes fadeUp {{ from {{ opacity: 0; transform: translateY(10px); }} to {{ opacity: 1; transform: none; }} }}
    .cell {{ animation: pulse 3s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
    @keyframes pulse {{ 0%, 100% {{ transform: scale(1); }} 50% {{ transform: scale(.72); }} }}
    .scan {{ animation: scan 6s linear infinite; }}
    @keyframes scan {{ from {{ transform: translateX(-200px); }} to {{ transform: translateX({W + 200}px); }} }}
  </style>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{t['bg']}"/><stop offset="1" stop-color="{t['bg2']}"/>
    </linearGradient>
    <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse">
      <circle cx="1.5" cy="1.5" r="1.2" fill="{t['grid']}"/>
    </pattern>
    <linearGradient id="beam" x1="0" x2="1">
      <stop offset="0" stop-color="{t['accent']}" stop-opacity="0"/>
      <stop offset=".5" stop-color="{t['accent']}" stop-opacity=".9"/>
      <stop offset="1" stop-color="{t['accent']}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="frame"><rect width="{W}" height="{H}" rx="16"/></clipPath>
  </defs>
  <g clip-path="url(#frame)">
    <rect width="{W}" height="{H}" fill="url(#bg)"/>
    <rect width="{W}" height="{H}" fill="url(#dots)"/>
    <rect class="scan" y="{H - 3}" width="200" height="3" fill="url(#beam)"/>
  </g>
  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="15.5" fill="none" stroke="{t['border']}"/>

  <g class="fade d1">
    <text x="{tx}" y="64" font-family="{MONO}" font-size="14" fill="{t['accent']}" letter-spacing="2">~/{esc(cfg['login']).lower()}</text>
  </g>
  <g class="fade d2">
    <text x="{tx - 3}" y="116" font-family="{FONT}" font-size="50" font-weight="700" fill="{t['text']}">{esc(name)}</text>
  </g>
  <g class="fade d3">
    <text x="{tx}" y="142" font-family="{FONT}" font-size="17" fill="{t['muted']}">{esc(role)}</text>
    <text x="{tx}" y="{ty}" font-family="{MONO}" font-size="{fs}" font-weight="700" fill="{t['accent2']}">&gt;</text>
    {''.join(phrases)}
  </g>
  <g class="fade d3">{''.join(cells)}</g>
</svg>
"""
