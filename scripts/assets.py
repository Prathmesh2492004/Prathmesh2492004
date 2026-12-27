"""Generate the profile README's images (dark theme): header, experience, skills, project cards.

Run from the repo root: python scripts/assets.py
"""
import os, sys

sys.path.insert(0, os.path.dirname(__file__))
from theme import FONT, THEMES, panel, svg, t, text_width, wrap

OUT = "assets"

PROJECTS = [
    ("kisaansathi", "KisaanSathi", "Live",
     "Tells farmers which of 12 government schemes they qualify for, with a rule engine that "
     "explains why, plus a hybrid-search RAG chat over 21 documents in English, Marathi and Hindi.",
     ["FastAPI", "ChromaDB", "BM25", "Groq LLM", "React", "Vite"]),
    ("devassist", "DevAssist", "AI · Backend",
     "Answers questions about any codebase with file-and-line citations, and reviews every pull "
     "request automatically through a GitHub App. Slow work runs in background workers.",
     ["FastAPI", "Next.js", "PostgreSQL + pgvector", "Redis", "Celery", "Claude API", "Docker"]),
    ("factorymind", "FactoryMind", "Live",
     "Finds machine faults from live sensor data. AI agents then diagnose the problem from the "
     "manuals and plan the repair, and a human approves every work order.",
     ["FastAPI", "LangGraph", "MQTT", "TimescaleDB", "pgvector", "Next.js"]),
    ("braintumor", "Brain Tumor Detection", "Live",
     "Classifies brain MRI scans into glioma, meningioma, pituitary or no tumour at 95% test "
     "accuracy (1,311 scans), with a Grad-CAM heatmap of the region behind each prediction.",
     ["Keras", "VGG16", "NumPy", "Grad-CAM", "Flask", "Vercel"]),
    ("careersage", "CareerSage AI", "Live",
     "Career guidance for Class 10 and 12 students: marks, a 20-question aptitude test and an "
     "interest inventory become the top three of 11 careers, with why each one fits.",
     ["scikit-learn", "Flask", "React", "Vite", "Vercel"]),
    ("weather", "Weather-Aware Truck Routing", "Full stack",
     "Ranks up to three truck routes by the forecast weather at each checkpoint's ETA, with "
     "load-weight rules and hours-of-service breaks, on a map with a 48-hour time slider.",
     ["Django", "React", "OSRM", "Open-Meteo", "Leaflet"]),
]


def save(name, content):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(content)


def header(mode):
    c = THEMES[mode]
    W, H = 960, 262
    b = [panel(W, H, c, 12)]
    b.append(f'<rect x="40" y="44" width="4" height="112" rx="2" fill="{c["accent"]}"/>')
    b.append(t(64, 90, "Prathmesh Bhilegaonkar", 44, c["title"], 600))
    b.append(t(64, 126, "Software Developer", 22, c["body"]))
    b.append(t(64, 156, "Python backend · Full stack · AI/ML", 17, c["accent"], 500))
    for row in range(4):
        for col in range(9):
            b.append(f'<circle cx="{752 + col * 20}" cy="{48 + row * 18}" r="2" fill="{c["border"]}"/>')
    # facts strip
    b.append(f'<rect x="1" y="186" width="{W - 2}" height="1" fill="{c["border"]}"/>')
    facts = [("Status", "Open to full-time roles"), ("Experience", "2 internships"),
             ("Education", "B.Tech CSE, 2026"), ("Location", "Pune · open to relocate")]
    cw = (W - 80) / len(facts)
    for i, (k, v) in enumerate(facts):
        x = 40 + i * cw
        b.append(t(x, 214, k.upper(), 12, c["text"], 600))
        if k == "Status":
            b.append(f'<circle cx="{x + 5}" cy="234" r="4.5" fill="{c["live"]}"/>')
            b.append(t(x + 16, 240, v, 16, c["title"], 500))
        else:
            b.append(t(x, 240, v, 16, c["title"], 500))
    save("header.svg", svg(W, H, "".join(b),
         "Prathmesh Bhilegaonkar, Software Developer: Python backend, full stack, AI/ML. "
         "Open to full-time roles. 2 internships. B.Tech CSE 2026. Pune, open to relocation."))


TIMELINE = [
    ("Aug 2026 - Dec 2026", "Software Developer Intern", "Nova IoT Systems · Pune", False, [
        "Developed applications that turn live IoT sensor data into clear, actionable results for end users",
        "Built React.js dashboards and visualizations for real-time device data",
        "Worked with hardware teams to connect device data feeds into the application layer"]),
    ("Jan 2026 - May 2026", "Front-end Developer Intern", "ITM Department, MIT ADT University · Pune", False, [
        "Developed and maintained a React.js web application for the ITM Department",
        "Implemented forms, dashboards and authentication UI with API integration"]),
    ("Graduated Jun 2026", "B.Tech, Computer Science Engineering", "MIT ADT University · Pune", False, [
        "Focus on OOP, DBMS, data structures and algorithms"]),
    ("Graduated Jun 2023", "Diploma, Information Technology", "Pimpri Chinchwad Polytechnic · Pune · 79%", False, []),
]


def timeline(mode):
    c = THEMES[mode]
    W, P, LX, TX = 960, 32, 212, 240
    body, y = [], 40
    marks = []
    for when, title, sub, current, points in TIMELINE:
        marks.append(y)
        body.append(t(P, y + 5, when, 15, c["accent"] if current else c["text"], 500))
        body.append(t(TX, y + 7, title, 20, c["title"], 600))
        body.append(t(TX, y + 32, sub, 15, c["text"]))
        yy = y + 62
        for p in points:
            for j, line in enumerate(wrap(p, 16, W - TX - P - 18)):
                if j == 0:
                    body.append(f'<circle cx="{TX + 4}" cy="{yy - 5}" r="2.5" fill="{c["text"]}"/>')
                body.append(t(TX + 18, yy, line, 16, c["body"]))
                yy += 24
        y = yy + (22 if points else 0)
    H = y - 6
    b = [panel(W, H, c, 12)]
    b.append(f'<rect x="{LX - 1}" y="{marks[0]}" width="2" height="{marks[-1] - marks[0]}" fill="{c["border"]}"/>')
    for m, (_, _, _, current, _) in zip(marks, TIMELINE):
        if current:
            b.append(f'<circle cx="{LX}" cy="{m}" r="9" fill="{c["live_bg"]}"/>')
            b.append(f'<circle cx="{LX}" cy="{m}" r="5" fill="{c["live"]}"/>')
        else:
            b.append(f'<circle cx="{LX}" cy="{m}" r="5" fill="{c["bg"]}" stroke="{c["text"]}" stroke-width="2"/>')
    alt = " ".join(f"{w}: {ti}, {su}. " + " ".join(p + "." for p in ps) for w, ti, su, _, ps in TIMELINE)
    save("experience.svg", svg(W, H, "".join(b + body), "Experience and education. " + alt))


SKILLS = [
    ("Languages", ["Python", "Java", "C++", "JavaScript", "SQL"]),
    ("Backend", ["FastAPI", "Django", "Flask", "Node.js", "Express", "Celery", "REST APIs", "JWT auth"]),
    ("Frontend", ["React", "Next.js", "Tailwind CSS", "Vite"]),
    ("AI / ML", ["RAG", "LLM APIs", "pgvector", "ChromaDB", "scikit-learn", "TensorFlow", "Pandas", "NumPy"]),
    ("Data", ["PostgreSQL", "MySQL", "MongoDB", "Redis", "SQLite", "Power BI"]),
    ("DevOps", ["Docker", "GitHub Actions", "Terraform", "AWS", "Vercel", "Render", "Git"]),
]


def skills(mode):
    c = THEMES[mode]
    W, P, CX = 960, 32, 180
    body, y = [], 32
    for i, (label, items) in enumerate(SKILLS):
        if i:
            body.append(f'<rect x="{P}" y="{y - 10}" width="{W - 2 * P}" height="1" fill="{c["border"]}"/>')
        body.append(t(P, y + 19, label, 15, c["title"], 600))
        x = CX
        for s in items:
            cw = text_width(s, 14) + 22
            if x + cw > W - P:
                x, y = CX, y + 36
            body.append(f'<rect x="{x:.0f}" y="{y}" width="{cw:.0f}" height="28" rx="6" fill="{c["chip"]}"/>')
            body.append(t(x + cw / 2, y + 19, s, 14, c["chip_text"], 400, "middle"))
            x += cw + 8
        y += 50
    H = y - 8
    alt = "Skills. " + " ".join(f"{l}: {', '.join(i)}." for l, i in SKILLS)
    save("skills.svg", svg(W, H, panel(W, H, c, 12) + "".join(body), alt))


def card(mode, key, title, tag, desc, stack):
    c = THEMES[mode]
    W, H, P = 460, 244, 24
    b = [panel(W, H, c)]
    b.append(t(P, 46, title, 21, c["title"], 600))
    tw = text_width(tag, 12, 500) + (32 if tag == "Live" else 20)
    if tag == "Live":
        b.append(f'<rect x="{W - P - tw:.0f}" y="28" width="{tw:.0f}" height="22" rx="11" fill="{c["live_bg"]}"/>')
        b.append(f'<circle cx="{W - P - tw + 13:.0f}" cy="39" r="3.5" fill="{c["live"]}"/>')
        b.append(t(W - P - 11, 43, tag, 12, c["live"], 600, "end"))
    else:
        b.append(f'<rect x="{W - P - tw:.0f}" y="28.5" width="{tw:.0f}" height="21" rx="10.5" '
                 f'fill="none" stroke="{c["border"]}"/>')
        b.append(t(W - P - tw / 2, 43, tag, 12, c["text"], 500, "middle"))
    y = 82
    for line in wrap(desc, 15, W - 2 * P)[:4]:
        b.append(t(P, y, line, 15, c["body"]))
        y += 22
    # stack chips, laid out in rows from the bottom
    rows, cur, cur_w = [], [], 0
    for s in stack:
        cw = text_width(s, 12) + 16
        if cur and cur_w + cw > W - 2 * P:
            rows.append(cur)
            cur, cur_w = [], 0
        cur.append((s, cw))
        cur_w += cw + 6
    rows.append(cur)
    cy = H - P - 24 - (len(rows) - 1) * 30
    for row in rows:
        x = P
        for s, cw in row:
            b.append(f'<rect x="{x:.0f}" y="{cy}" width="{cw:.0f}" height="24" rx="6" fill="{c["chip"]}"/>')
            b.append(t(x + cw / 2, cy + 16, s, 12, c["chip_text"], 400, "middle"))
            x += cw + 6
        cy += 30
    save(f"card-{key}.svg", svg(W, H, "".join(b), f"{title}: {desc} Built with {', '.join(stack)}."))


def main():
    global OUT
    OUT = sys.argv[1] if len(sys.argv) > 1 else "assets"
    mode = "dark"
    header(mode)
    timeline(mode)
    skills(mode)
    for p in PROJECTS:
        card(mode, *p)
    print("wrote", len(os.listdir(OUT)), "files to", OUT)


if __name__ == "__main__":
    main()
