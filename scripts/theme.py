"""Paletas dos SVGs. Cada arquivo sai em duas versões: dark e light."""
from xml.sax.saxutils import escape

FONT = "'Segoe UI', Ubuntu, 'Helvetica Neue', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Cascadia Code', Consolas, 'Courier New', monospace"

THEMES = {
    "dark": {
        "bg": "#0b1020",
        "bg2": "#111a30",
        "border": "#1f2a44",
        "text": "#e6edf3",
        "muted": "#8b98b0",
        "accent": "#5eead4",
        "accent2": "#fbbf24",
        "grid": "#1a2440",
        # Níveis do gráfico 3D (0 = sem contribuição)
        "levels": ["#1a2238", "#134e4a", "#0f766e", "#14b8a6", "#5eead4"],
    },
    "light": {
        "bg": "#fbfaf7",
        "bg2": "#f1eee7",
        "border": "#e2ddd2",
        "text": "#1f2328",
        "muted": "#667085",
        "accent": "#0f766e",
        "accent2": "#b45309",
        "grid": "#e9e4d9",
        "levels": ["#e7e2d8", "#99f6e4", "#2dd4bf", "#0d9488", "#115e59"],
    },
}


def esc(text):
    return escape(str(text), {'"': "&quot;"})


def shade(hex_color, factor):
    """Escurece (factor < 1) ou clareia (factor > 1) uma cor hex."""
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    if factor < 1:
        r, g, b = (int(c * factor) for c in (r, g, b))
    else:
        r, g, b = (int(c + (255 - c) * (factor - 1)) for c in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


def wrap(text, max_chars, max_lines):
    words, lines, cur = (text or "").split(), [], ""
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) <= max_chars:
            cur = f"{cur} {w}".strip()
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1].rstrip(".,;:") + "…"
    return lines
