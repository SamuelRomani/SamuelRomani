"""Gera todos os SVGs em assets/ e o README.md a partir do README.template.md.

Uso:  GH_TOKEN=... python scripts/generate.py
"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import cards  # noqa: E402
import contrib3d  # noqa: E402
import header  # noqa: E402
from github_data import fetch  # noqa: E402
from theme import THEMES  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"


def picture(name, alt, width=None, link=None):
    """<picture> que troca o SVG conforme o tema (claro/escuro) de quem visita."""
    w = f' width="{width}"' if width else ""
    tag = (
        f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">'
        f'<img src="assets/{name}-light.svg" alt="{alt}"{w}></picture>'
    )
    return f'<a href="{link}">{tag}</a>' if link else tag


def write(name, theme, svg):
    (ASSETS / f"{name}-{theme}.svg").write_text(svg, encoding="utf-8")


def main():
    cfg = json.loads((ROOT / "profile.json").read_text(encoding="utf-8"))
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        sys.exit("Defina GH_TOKEN com um token do GitHub.")

    data = fetch(cfg["login"], token, set(cfg.get("ignore_languages", [])))
    ASSETS.mkdir(exist_ok=True)

    # Projetos de repositórios arquivados saem do perfil.
    projects = [p for p in cfg["projects"] if p["repo"] not in data["archived"]]
    for old in ASSETS.glob("project-*.svg"):
        old.unlink()

    project_cells = []
    for theme, t in THEMES.items():
        write("header", theme, header.render(cfg, t))
        write("stats", theme, cards.stats(data, t))
        write("languages", theme, cards.languages(data, t))
        write("contributions-3d", theme, contrib3d.render(data, t))
        for p in projects:
            repo = data["repos"].get(p["repo"]) or {"name": p["repo"]}
            write(f"project-{p['repo']}", theme, cards.project(p, repo, t))

    for p in projects:
        repo = data["repos"].get(p["repo"]) or {}
        link = p.get("link") or repo.get("homepageUrl") or (None if repo.get("isPrivate") else repo.get("url"))
        title = p.get("title") or p["repo"]
        project_cells.append(picture(f"project-{p['repo']}", title, 400, link))

    rows = []
    for i in range(0, len(project_cells), 2):
        rows.append("<p>\n  " + "\n  ".join(project_cells[i:i + 2]) + "\n</p>")

    readme = (ROOT / "README.template.md").read_text(encoding="utf-8")
    readme = (
        readme.replace("{{HEADER}}", picture("header", cfg["name"]))
        .replace("{{PROJECTS}}", "\n".join(rows))
        .replace("{{STATS}}", picture("stats", "Estatísticas do GitHub", 400))
        .replace("{{LANGUAGES}}", picture("languages", "Linguagens mais usadas", 400))
        .replace("{{CONTRIB3D}}", picture("contributions-3d", "Contribuições em 3D"))
    )
    (ROOT / "README.md").write_text(readme, encoding="utf-8")

    print(f"ok: {data['contributions_year']} contribuições, {data['repo_count']} repositórios, "
          f"{len(data['languages'])} linguagens")


if __name__ == "__main__":
    main()
