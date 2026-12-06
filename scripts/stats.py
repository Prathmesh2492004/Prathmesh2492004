"""Build the contribution grid (grid.svg) and activity card (stats.svg), dark theme, from the GraphQL API.

Usage: GH_TOKEN=... python scripts/stats.py <out_dir> [login]
Runs in the profile workflow and is published to the output branch.
"""
import json, os, sys, urllib.request

sys.path.insert(0, os.path.dirname(__file__))
from theme import THEMES, panel, svg, t, text_width

QUERY = """query($login:String!){user(login:$login){
  pullRequests{totalCount}
  repositories(ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,first:100){
    totalCount
    nodes{languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}
  contributionsCollection{totalCommitContributions contributionCalendar{totalContributions
    weeks{contributionDays{date weekday contributionCount contributionLevel}}}}}}"""

SKIP_LANGS = {"Jupyter Notebook", "Procfile", "Dockerfile", "Makefile", "Batchfile", "Shell", "PowerShell", "Mako"}


def fetch(login, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit(f"GraphQL error: {data['errors']}")
    return data["data"]["user"]


def summarise(u):
    cc = u["contributionsCollection"]
    metrics = [
        (cc["contributionCalendar"]["totalContributions"], "Contributions, last year"),
        (cc["totalCommitContributions"], "Commits, last year"),
        (u["pullRequests"]["totalCount"], "Pull requests"),
        (u["repositories"]["totalCount"], "Public repositories"),
    ]
    langs = {}
    for n in u["repositories"]["nodes"]:
        for e in n["languages"]["edges"]:
            if e["node"]["name"] not in SKIP_LANGS:
                langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    total = sum(langs.values()) or 1
    top = sorted(langs.items(), key=lambda kv: -kv[1])[:5]
    rest = total - sum(s for _, s in top)
    shares = [(n, s / total) for n, s in top] + ([("Other", rest / total)] if rest > 0 else [])
    return metrics, shares


def card(mode, metrics, shares):
    c = THEMES[mode]
    W, H, P = 960, 220, 32
    b = [panel(W, H, c, 12)]
    col_w = (W - 2 * P) / len(metrics)
    for i, (val, label) in enumerate(metrics):
        x = P + i * col_w
        if i:
            b.append(f'<rect x="{x - 16:.0f}" y="30" width="1" height="56" fill="{c["border"]}"/>')
        b.append(t(x, 64, f"{val:,}", 30, c["title"], 600))
        b.append(t(x, 86, label, 13, c["text"]))
    b.append(t(P, 128, "Languages in public repositories", 13, c["text"], 500))
    # stacked bar
    bw, x = W - 2 * P, P
    b.append(f'<clipPath id="bar"><rect x="{P}" y="140" width="{bw}" height="10" rx="5"/></clipPath>')
    b.append(f'<g clip-path="url(#bar)"><rect x="{P}" y="140" width="{bw}" height="10" fill="{c["track"]}"/>')
    for i, (_, share) in enumerate(shares):
        w = share * bw
        b.append(f'<rect x="{x:.1f}" y="140" width="{w + 0.5:.1f}" height="10" fill="{c["langs"][i % 6]}"/>')
        x += w
    b.append("</g>")
    x = P
    for i, (name, share) in enumerate(shares):
        label = f"{name} {share * 100:.0f}%"
        b.append(f'<circle cx="{x + 5}" cy="179" r="5" fill="{c["langs"][i % 6]}"/>')
        b.append(t(x + 16, 184, name, 13, c["body"], 500))
        b.append(t(x + 22 + text_width(name, 13, 500) * 1.1, 184, f"{share * 100:.0f}%", 13, c["text"]))
        x += 40 + text_width(label, 13, 500) * 1.1 + 12
    alt = ("GitHub activity: " + ", ".join(f"{v:,} {l.lower()}" for v, l in metrics) +
           ". Languages: " + ", ".join(f"{n} {s * 100:.0f}%" for n, s in shares))
    return svg(W, H, "".join(b), alt)


LEVELS = {"NONE": "#161b22", "FIRST_QUARTILE": "#0e4429", "SECOND_QUARTILE": "#006d32",
          "THIRD_QUARTILE": "#26a641", "FOURTH_QUARTILE": "#39d353"}
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def grid(mode, u):
    """Contribution calendar for the last year, like GitHub's own graph."""
    c = THEMES[mode]
    cal = u["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"]
    W, P, LX = 960, 32, 68
    cell = min(16, (W - LX - P) / len(weeks))
    sq = cell - 3
    top = 96
    b = [t(P, 48, f'{cal["totalContributions"]:,} contributions in the last year', 18, c["title"], 600)]
    b.append(t(W - P, 48, "Updated every 6 hours", 13, c["text"], 400, "end"))
    for d, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        b.append(t(P, top + d * cell + sq - 2, name, 12, c["text"]))
    last_month = None
    for w, week in enumerate(weeks):
        x = LX + w * cell
        month = int(week["contributionDays"][0]["date"][5:7])
        if month != last_month:
            if w < len(weeks) - 2 and (last_month is not None or len(weeks) - w > 50):
                b.append(t(x, top - 10, MONTHS[month - 1], 12, c["text"]))
            last_month = month
        for day in week["contributionDays"]:
            y = top + day["weekday"] * cell
            n = day["contributionCount"]
            tip = f'{n} contribution{"s" if n != 1 else ""} on {day["date"]}'
            b.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{sq:.1f}" height="{sq:.1f}" rx="2.5" '
                     f'fill="{LEVELS[day["contributionLevel"]]}"><title>{tip}</title></rect>')
    ly = top + 7 * cell + 20
    lx = W - P - 5 * cell - 36
    b.append(t(lx - 8, ly + sq - 2, "Less", 12, c["text"], 400, "end"))
    for i, col in enumerate(LEVELS.values()):
        b.append(f'<rect x="{lx + i * cell:.1f}" y="{ly:.1f}" width="{sq:.1f}" height="{sq:.1f}" rx="2.5" fill="{col}"/>')
    b.append(t(lx + 5 * cell + 6, ly + sq - 2, "More", 12, c["text"]))
    H = round(ly + sq + 26)
    alt = f'GitHub contribution graph: {cal["totalContributions"]:,} contributions in the last year'
    return svg(W, H, panel(W, H, c, 12) + "".join(b), alt)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "dist"
    login = sys.argv[2] if len(sys.argv) > 2 else "Prathmesh2492004"
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        raise SystemExit("Set GH_TOKEN")
    user = fetch(login, token)
    metrics, shares = summarise(user)
    os.makedirs(out, exist_ok=True)
    for name, content in (("stats.svg", card("dark", metrics, shares)), ("grid.svg", grid("dark", user))):
        path = os.path.join(out, name)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        print("wrote", path)


if __name__ == "__main__":
    main()
