"""Cards estáticos (com entrada animada): estatísticas, linguagens e projetos."""
from theme import FONT, MONO, esc, wrap

ANIM = """
    .in { opacity: 0; animation: in .6s ease-out forwards; }
    @keyframes in { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: none; } }
    .grow { transform-box: fill-box; transform-origin: left; transform: scaleX(0); animation: grow 1s cubic-bezier(.2,.8,.2,1) forwards; }
    @keyframes grow { to { transform: scaleX(1); } }
"""


def _frame(w, h, t, body, label):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">
  <title>{esc(label)}</title>
  <style>{ANIM}</style>
  <rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="12" fill="{t['bg']}" stroke="{t['border']}"/>
{body}
</svg>
"""


def _fmt(n):
    return f"{n:,}".replace(",", ".")


def stats(d, t):
    w, h = 495, 200
    items = [
        ("Contribuições (12 meses)", _fmt(d["contributions_year"])),
        ("Commits no total", _fmt(d["commits_total"])),
        ("Pull requests (12 meses)", _fmt(d["prs_year"])),
        ("Dias ativos (12 meses)", _fmt(d["streaks"]["active_days"])),
        ("Repositórios", f"{d['repo_count']}" + (f" ({d['private_repo_count']} privados)" if d["private_repo_count"] else "")),
        ("Maior sequência", f"{d['streaks']['best']} dias"),
    ]
    rows = []
    for i, (label, value) in enumerate(items):
        col, row = i % 2, i // 2
        x, y = 28 + col * 235, 78 + row * 42
        rows.append(f"""  <g class="in" style="animation-delay:{0.1 + i * 0.08:.2f}s">
    <text x="{x}" y="{y}" font-family="{FONT}" font-size="12" fill="{t['muted']}">{esc(label)}</text>
    <text x="{x}" y="{y + 20}" font-family="{FONT}" font-size="18" font-weight="700" fill="{t['text']}">{esc(value)}</text>
  </g>""")
    body = f"""  <text x="28" y="40" font-family="{FONT}" font-size="17" font-weight="700" fill="{t['accent']}" class="in">Números do GitHub</text>
"""
    if d["private_repo_count"]:
        body += f'  <text x="{w - 28}" y="40" text-anchor="end" font-family="{MONO}" font-size="11" fill="{t["muted"]}" class="in">inclui privados</text>\n'
    body += "\n".join(rows)
    return _frame(w, h, t, body, "Estatísticas do GitHub")


def languages(d, t, top=6):
    w, h = 495, 200
    langs = d["languages"][:top]
    other = 100 - sum(l["pct"] for l in langs)
    if other > 0.5:
        langs = langs + [{"name": "Outras", "color": t["muted"], "pct": other}]
    bar_x, bar_w, bar_y = 28, w - 56, 58
    segs, x = [], bar_x
    for i, l in enumerate(langs):
        sw = bar_w * l["pct"] / 100
        segs.append(f'<rect x="{x:.1f}" y="{bar_y}" width="{max(sw, 1):.1f}" height="10" fill="{l["color"]}" class="grow" style="animation-delay:{i * 0.08:.2f}s"/>')
        x += sw
    legend = []
    for i, l in enumerate(langs):
        col, row = i % 2, i // 2
        lx, ly = 28 + col * 230, 100 + row * 26
        legend.append(f"""  <g class="in" style="animation-delay:{0.3 + i * 0.06:.2f}s">
    <circle cx="{lx + 5}" cy="{ly - 4}" r="5" fill="{l['color']}"/>
    <text x="{lx + 16}" y="{ly}" font-family="{FONT}" font-size="13" fill="{t['text']}">{esc(l['name'])} <tspan fill="{t['muted']}">{l['pct']:.1f}%</tspan></text>
  </g>""")
    body = f"""  <text x="28" y="40" font-family="{FONT}" font-size="17" font-weight="700" fill="{t['accent']}" class="in">Linguagens mais usadas</text>
  <clipPath id="bar"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="10" rx="5"/></clipPath>
  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="10" rx="5" fill="{t['grid']}"/>
  <g clip-path="url(#bar)">{''.join(segs)}</g>
""" + "\n".join(legend)
    return _frame(w, h, t, body, "Linguagens mais usadas")


STATUS = {
    "no-ar": ("no ar", "accent"),
    "construindo": ("em construção", "accent2"),
    "estavel": ("estável", "muted"),
}


def project(p, repo, t):
    w, h = 495, 160
    title = p.get("title") or repo["name"]
    desc = p.get("description") or (repo or {}).get("description") or ""
    lang = p.get("language") or ((repo or {}).get("primaryLanguage") or {})
    lang_name = lang.get("name") if isinstance(lang, dict) else lang
    lang_color = lang.get("color") if isinstance(lang, dict) else t["muted"]
    label, color_key = STATUS.get(p.get("status", "estavel"), STATUS["estavel"])
    badge_w = len(label) * 6.8 + 22
    private = bool(repo and repo.get("isPrivate"))

    desc_lines = wrap(desc, 62, 3)
    desc_svg = "".join(
        f'<text x="28" y="{78 + i * 19}" font-family="{FONT}" font-size="13.5" fill="{t["muted"]}">{esc(line)}</text>'
        for i, line in enumerate(desc_lines)
    )
    tags = []
    if lang_name:
        tags.append(f'<circle cx="33" cy="{h - 25}" r="5" fill="{lang_color or t["muted"]}"/>'
                    f'<text x="44" y="{h - 21}" font-family="{FONT}" font-size="12" fill="{t["text"]}">{esc(lang_name)}</text>')
    stack = p.get("stack", "")
    if stack:
        sx = 44 + (len(lang_name or "") * 7 + 18 if lang_name else -16)
        tags.append(f'<text x="{sx}" y="{h - 21}" font-family="{MONO}" font-size="11" fill="{t["muted"]}">{esc(stack)}</text>')

    lock = ""
    if private:
        lock = f'<text x="{w - 28 - badge_w - 10}" y="40" text-anchor="end" font-family="{MONO}" font-size="11" fill="{t["muted"]}">privado</text>'

    body = f"""  <g class="in">
    <text x="28" y="44" font-family="{FONT}" font-size="18" font-weight="700" fill="{t['text']}">{esc(title)}</text>
    <rect x="{w - 28 - badge_w}" y="25" width="{badge_w}" height="22" rx="11" fill="none" stroke="{t[color_key]}"/>
    <text x="{w - 28 - badge_w / 2}" y="40" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="600" fill="{t[color_key]}">{esc(label)}</text>
    {lock}
  </g>
  <g class="in" style="animation-delay:.15s">{desc_svg}</g>
  <g class="in" style="animation-delay:.3s">{''.join(tags)}</g>
  <clipPath id="card"><rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="12"/></clipPath>
  <rect x="0" y="0" width="4" height="{h}" fill="{t[color_key]}" clip-path="url(#card)"/>"""
    return _frame(w, h, t, body, f"Projeto: {title}")
