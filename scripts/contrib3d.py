"""Gráfico de contribuições dos últimos 12 meses em 3D isométrico."""
import math
from datetime import date

from theme import FONT, MONO, esc, shade

W, H = 1000, 560
S = 14                      # tamanho da célula
C = math.cos(math.radians(30))
MAX_H = 90                  # altura da barra no dia mais forte
GAP = 0.84                  # encolhe o topo para sobrar um respiro entre barras

MONTHS = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def _level(count, quartiles):
    if count == 0:
        return 0
    for i, q in enumerate(quartiles, start=1):
        if count <= q:
            return i
    return 4


def _pts(points):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in points)


def render(d, t):
    days = d["days"]
    counts = sorted(x["contributionCount"] for x in days if x["contributionCount"])
    peak = counts[-1] if counts else 1
    quart = [counts[int(len(counts) * f)] if counts else 1 for f in (0.25, 0.5, 0.75)]

    ox, oy = 136, 24
    bars = []
    for w, week in enumerate(d["weeks"]):
        for day in week["contributionDays"]:
            wd = day["weekday"]
            n = day["contributionCount"]
            hgt = 3 if n == 0 else 6 + math.sqrt(n / peak) * MAX_H
            bars.append((w + wd, w, wd, n, hgt, day["date"]))
    bars.sort()

    polys = []
    for _, w, wd, n, hgt, dt in bars:
        cx = ox + (w - wd) * S * C
        cy = oy + (w + wd) * S * 0.5 + MAX_H
        hx, hy = S * C * GAP, S * 0.5 * GAP
        top, right, bottom, left = (cx, cy - hy), (cx + hx, cy), (cx, cy + hy), (cx - hx, cy)
        up = lambda p: (p[0], p[1] - hgt)
        color = t["levels"][_level(n, quart)]
        dark = t["bg"].startswith("#0")
        lf, rf = (0.72, 0.52) if dark else (0.86, 0.72)
        delay = w * 0.025
        tip = f"{n} contribuiç{'ão' if n == 1 else 'ões'} em {dt[8:10]}/{dt[5:7]}"
        polys.append(
            f'<g class="bar" style="animation-delay:{delay:.2f}s"><title>{tip}</title>'
            f'<polygon points="{_pts([up(left), up(bottom), bottom, left])}" fill="{shade(color, lf)}"/>'
            f'<polygon points="{_pts([up(bottom), up(right), right, bottom])}" fill="{shade(color, rf)}"/>'
            f'<polygon points="{_pts([up(top), up(right), up(bottom), up(left)])}" fill="{color}"/></g>'
        )

    # Meses ao longo da borda da frente (lado do domingo -> sábado = 6).
    labels, last = [], None
    for w, week in enumerate(d["weeks"]):
        first = week["contributionDays"][0]["date"]
        m = int(first[5:7])
        if m != last and int(first[8:10]) <= 7 and w > 0:
            x = ox + (w - 7.6) * S * C
            y = oy + (w + 7.6) * S * 0.5 + MAX_H
            labels.append(f'<text x="{x:.0f}" y="{y:.0f}" font-family="{MONO}" font-size="11" fill="{t["muted"]}" '
                          f'transform="rotate(30 {x:.0f} {y:.0f})">{MONTHS[m - 1]}</text>')
        last = m

    st = d["streaks"]
    top_day = st["top_day"]
    top_txt = f"{top_day['contributionCount']} em {top_day['date'][8:10]}/{top_day['date'][5:7]}" if top_day else "-"
    total = d["contributions_year"]
    total_fmt = f"{total:,}".replace(",", ".")

    legend = "".join(
        f'<rect x="{100 + i * 18}" y="{H - 75}" width="13" height="13" rx="2" fill="{c}"/>'
        for i, c in enumerate(t["levels"])
    )

    updated = d["generated_at"].strftime("%d/%m/%Y")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Contribuições no GitHub nos últimos 12 meses: {total}">
  <title>Contribuições no GitHub nos últimos 12 meses</title>
  <style>
    .bar {{ opacity: 0; animation: rise .5s ease-out forwards; }}
    @keyframes rise {{ from {{ opacity: 0; transform: translateY(14px); }} to {{ opacity: 1; transform: none; }} }}
    .in {{ opacity: 0; animation: in .8s ease-out .3s forwards; }}
    @keyframes in {{ to {{ opacity: 1; }} }}
  </style>
  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="16" fill="{t['bg']}" stroke="{t['border']}"/>

  <g class="in">
    <text x="{W - 48}" y="62" text-anchor="end" font-family="{FONT}" font-size="15" fill="{t['accent']}" font-weight="700">Contribuições · últimos 12 meses</text>
    <text x="{W - 48}" y="122" text-anchor="end" font-family="{FONT}" font-size="58" font-weight="800" fill="{t['text']}">{total_fmt}</text>
    <text x="{W - 48}" y="152" text-anchor="end" font-family="{FONT}" font-size="13.5" fill="{t['muted']}">{d['commits_year']} commits · {d['prs_year']} pull requests · {st['active_days']} dias ativos</text>
  </g>

  <g>{''.join(polys)}</g>
  <g class="in">{''.join(labels)}</g>

  <g class="in">
    <text x="60" y="{H - 132}" font-family="{FONT}" font-size="12.5" fill="{t['muted']}">Maior sequência</text>
    <text x="60" y="{H - 108}" font-family="{FONT}" font-size="20" font-weight="700" fill="{t['text']}">{st['best']} dias</text>
    <text x="200" y="{H - 132}" font-family="{FONT}" font-size="12.5" fill="{t['muted']}">Dia mais forte</text>
    <text x="200" y="{H - 108}" font-family="{FONT}" font-size="20" font-weight="700" fill="{t['text']}">{esc(top_txt)}</text>
    <text x="60" y="{H - 64}" font-family="{FONT}" font-size="11" fill="{t['muted']}">menos</text>
    {legend}
    <text x="{100 + 5 * 18 + 2}" y="{H - 64}" font-family="{FONT}" font-size="11" fill="{t['muted']}">mais</text>
    <text x="60" y="{H - 34}" font-family="{MONO}" font-size="10.5" fill="{t['muted']}">atualizado em {updated} via GitHub Actions</text>
  </g>
</svg>
"""
