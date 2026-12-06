"""Shared look for the profile's SVG images: light and dark variants, system fonts."""
from xml.sax.saxutils import escape

FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif"

THEMES = {
    "light": dict(bg="#ffffff", border="#d1d9e0", title="#1f2328", text="#59636e", body="#1f2328",
                  accent="#0969da", chip="#f6f8fa", chip_text="#1f2328", track="#eef1f4",
                  live="#1a7f37", live_bg="#dafbe1",
                  langs=["#0969da", "#54aeff", "#1a7f37", "#bf8700", "#8250df", "#6e7781"]),
    "dark": dict(bg="#0d1117", border="#30363d", title="#e6edf3", text="#9198a1", body="#c9d1d9",
                 accent="#4493f8", chip="#21262d", chip_text="#c9d1d9", track="#21262d",
                 live="#3fb950", live_bg="#12261e",
                 langs=["#4493f8", "#79c0ff", "#3fb950", "#d29922", "#a371f7", "#8b949e"]),
}


def text_width(s, size, weight=400):
    """Rough width of a string in a sans-serif system font."""
    narrow = set("iljtfr.,:;'|!() ")
    wide = set("mwMW@%")
    w = 0.0
    for ch in s:
        if ch in narrow:
            w += 0.3
        elif ch in wide:
            w += 0.85
        elif ch.isupper() or ch.isdigit():
            w += 0.62
        else:
            w += 0.53
    return w * size * (1.05 if weight >= 600 else 1.0)


def wrap(s, size, max_w):
    lines, cur = [], ""
    for word in s.split():
        trial = f"{cur} {word}".strip()
        if text_width(trial, size) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def t(x, y, s, size, fill, weight=400, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}">{escape(s)}</text>')


def svg(w, h, body, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(label)}"><title>{escape(label)}</title>{body}</svg>')


def panel(w, h, c, r=10):
    return (f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{r}" '
            f'fill="{c["bg"]}" stroke="{c["border"]}"/>')
