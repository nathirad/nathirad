"""Builds every card in assets/ (desktop) and assets/m/ (phone), plus README.md.

Run from anywhere:  python3 scripts/build.py      (needs Pillow; macOS for SF Pro text metrics)
All wording lives in the CONTENT section below: edit it there and re-run.
The live activity card is drawn separately by scripts/activity.py (GitHub Action).
"""
import base64, io, re
from pathlib import Path
from PIL import Image, ImageFont
from theme import (USER, RAW, FONT, MONO, INK, TEXT, MUTED, DIM, CYAN, VIOLET, EMERALD, AMBER, PINK, SKY, TILE,
                   DESKTOP, MOBILE, esc, panel, header, tile_stat)

REPO = Path(__file__).resolve().parent.parent
SRC = REPO / "scripts" / "src"

# ============================== CONTENT (from the CV) ==============================
NAME = ("Natchapon", "Thiradechanun.")
ROLE = ("Applied AI Builder · Computer Science @ KMITL", "Applied AI Builder · CS @ KMITL")
CHIP = ("Super AI Engineer · Season 6", "AIAT × SuperAI")
FOCUS = ["LLM & RAG", "Computer Vision", "Agentic AI", "Kaggle"]
HIGHLIGHTS = [
    ("4th Place · Honorable Mention", "Microsoft AI Hackathon 2026"),
    ("Top 21 Finalist", "BDI Open Hackathon 2026"),
    ("Rank 880 of 6,629", "Kaggle · RSNA Knee MRI 2026"),
    ("Google Student Ambassador", "Batch 2 · Google Thailand"),
]

ABOUT_HEADING = "Hey, I'm Natchapon."
ABOUT = ("I'm a **Computer Science** student at **KMITL** who builds practical AI systems from data to deployment: "
         "[[LLM & RAG pipelines]], [[computer vision]] and [[agentic workflows]] with human approval gates. "
         "I like getting a model out of the notebook and into a product people can actually use.")
FEATURE = ("Super AI Engineer · Season 6", "AIAT × SuperAI",
           "Completed **4 baselines across 5 domains** in Level 1 (NLP, tabular ML, computer vision). "
           "Built a Hybrid RAG for the FahMai challenge with bge-m3 + bge-reranker-v2-m3 that reached a "
           "**0.90 private score**, plus an election-document OCR pipeline on Typhoon OCR.")
BULLETS = [
    "Studying **B.Sc. Computer Science** at King Mongkut's Institute of Technology Ladkrabang (2025 – 2029)",
    "Former **Robotics & AI Teaching Assistant** at Kasetsart University: a 10-week internship teaching "
    "3D-printed robots, Python, C++ and computer vision",
    "Selected as a **Google Student Ambassador**, Batch 2 (2026)",
    "Now competing in **AI Thailand Hackathon 2026** at Chulalongkorn University as a Top 30 finalist",
]
SIGNAL = [  # label, value, caption, color, bar fill
    ("COMPETITIONS", "12+", "hackathons & challenges", CYAN, 0.85),
    ("KNEE MRI AUC", "0.873", "5-fold ConvNeXt-T, OOF", VIOLET, 0.873),
    ("ANOMALY ACC.", "98.56%", "SmartFactory TwinOps AI", EMERALD, 0.9856),
    ("RAG SCORE", "0.90", "FahMai private board", AMBER, 0.90),
]

TIER = {"place": AMBER, "final": CYAN, "select": VIOLET}
AWARDS = [
    ("AI & DATA HACKATHONS", [
        ("place", "4th Place · Honorable Mention, Best AI Solution",
         "Microsoft AI Engineering Skills & Hackathon for Employment 2026 · AIAT × Microsoft"),
        ("final", "Top 21 Finalist", "BDI Open Hackathon 2026 · Big Data Institute, AWS & OGP Singapore"),
        ("final", "Top 30 Finalist · in progress", "AI Thailand Hackathon 2026 · Chulalongkorn University"),
        ("select", "Selected · 40 Teams", "OpenAI × Sea Hackathon 2026 · Shopee, Bangkok"),
        ("select", "Selected · 40 Teams", "Cyber Warrior Hackathon · KMUTT"),
    ]),
    ("KAGGLE & ML", [
        ("final", "Rank 880 of 6,629", "RSNA Knee Abnormality Detection AI Challenge 2026 · Kaggle"),
        ("place", "Private Score 0.90", "FahMai RAG Challenge · Super AI Engineer Season 6"),
    ]),
    ("ROBOTICS & SPACE", [
        ("place", "4th Place", "CARC Drone Competition 2025 · GAMMACO"),
        ("final", "19th Place", "4th Kibo Robot Programming Challenge 2024 · JAXA"),
    ]),
    ("PROGRAMS", [
        ("select", "Google Student Ambassador · Batch 2", "Google Thailand · mission completed, 2026"),
        ("select", "Super AI Engineer · Season 6", "AIAT × SuperAI · Level 1, 4 baselines / 5 domains"),
        ("select", "LLM Continued Pre-training & Fine-tuning", "Bootcamp · NECTEC"),
    ]),
]
ALSO = ("KBTG × Samsung Hackathon  ·  Yes Talent Gen AI Hackathon 2025 (Mitr Phol)  ·  "
        "U-Hackathon 2026, AI Track (FLOW Summit)  ·  AI Thailand Benchmark 2026")
ORGS = ["microsoft", "google", "openai", "aws", "kaggle", "shopee"]

PROJECTS = [  # repo, title, event tag, description, stack, ring fill, ring value, ring label, color
    ("floodtir", "Floodtir", "BDI OPEN HACKATHON 2026 · TOP 21",
     "Flood intelligence for Bangkok: fuses water-level, rainfall, drainage and citizen reports into one "
     "situation model, estimates flood depth from photos and keeps dispatch behind a human approval gate.",
     "FastAPI · PostGIS · YOLOE · SAM3 · ThaiLLM", 0.78, "−78%", "params", CYAN),
    ("smart-factory-TwinOpsAI-Demo", "SmartFactory TwinOps AI", "MICROSOFT AI HACKATHON 2026 · 4TH",
     "Agentic digital twin for predictive maintenance. Six agents read PLC, SCADA and energy telemetry, "
     "flag anomalies and draft SOP-grounded work orders for human review.",
     "Azure Digital Twins · IoT Hub · Fabric · FastAPI", 0.9856, "98.6%", "accuracy", EMERALD),
    ("rsna-knee-solo", "Misa-Amane · Knee MRI", "RSNA KNEE AI CHALLENGE 2026 · KAGGLE",
     "2.5D ConvNeXt-T reader for 12 knee MRI findings, trained on report-derived weak labels across five "
     "folds and calibrated against expert annotations.",
     "PyTorch · ConvNeXt · FP16 · Kaggle T4", 0.873, "0.873", "macro AUC", VIOLET),
    ("WalkWe", "WalkWe", "OPENAI × SEA HACKATHON 2026",
     "Agentic walking assistant. Intent, Planner, Critic and Companion agents plan shaded, well-lit routes "
     "and check every suggestion against the same route evidence.",
     "GPT · MCP server · ElevenLabs · Node.js", 1.0, "33/33", "tests", SKY),
    ("U-Hackathon", "U-Guard", "U-HACKATHON 2026 · AI TRACK",
     "Risk-checking layer for U-Bot: scores token-unlock supply risk from 0 to 100 before a buy or hold, "
     "explains it in Thai or English and asks before acting.",
     "Qwen · MCP · TypeScript · ElevenLabs", 1.0, "33/33", "tests", PINK),
    ("Super-AI-EngineerSS6", "FahMai Hybrid RAG", "SUPER AI ENGINEER SEASON 6",
     "Thai question answering with hybrid retrieval: chunking, bge-m3 embeddings and bge-reranker-v2-m3 "
     "reranking on top of the OpenThaiGPT API.",
     "OpenThaiGPT · bge-m3 · Reranker · Python", 0.90, "0.90", "private", AMBER),
]
MORE_LINKS = [("aegis-one-smart-helmet", "Aegis-One Helmet")]

STACK = [  # icon names from scripts/src/icons, or "#Text" for a tool without a logo
    ("Languages", ["python", "javascript", "typescript", "html5", "css3", "cplusplus", "#SQL"]),
    ("ML & Data", ["pytorch", "tensorflow", "scikitlearn", "jupyter", "kaggle",
                   "#XGBoost", "#LightGBM", "#CatBoost", "#AutoGluon"]),
    ("LLM & Agents", ["huggingface", "langchain", "langgraph", "llamaindex", "vllm", "ollama", "unsloth",
                      "openai", "gemini", "qwen", "elevenlabs", "#MLX"]),
    ("Vision", ["opencv", "ultralytics", "mediapipe", "#SAM", "#Depth Anything", "#Typhoon OCR", "#VLMs"]),
    ("Web & Backend", ["fastapi", "nodejs", "react", "nextjs", "vite"]),
    ("Databases", ["postgresql", "mongodb", "supabase", "neo4j"]),
    ("Cloud & Tools", ["aws", "azure", "googlecloud", "vercel", "cloudflare", "docker", "github"]),
]

NAMES = {  # display names for the icon files, used in the README alt text
    "python": "Python", "javascript": "JavaScript", "typescript": "TypeScript", "html5": "HTML5", "css3": "CSS3",
    "cplusplus": "C++", "pytorch": "PyTorch", "tensorflow": "TensorFlow", "scikitlearn": "scikit-learn",
    "jupyter": "Jupyter", "kaggle": "Kaggle", "huggingface": "Hugging Face", "langchain": "LangChain",
    "langgraph": "LangGraph", "llamaindex": "LlamaIndex", "vllm": "vLLM", "ollama": "Ollama", "unsloth": "Unsloth",
    "openai": "OpenAI", "gemini": "Gemini", "qwen": "Qwen", "elevenlabs": "ElevenLabs", "opencv": "OpenCV",
    "ultralytics": "Ultralytics YOLO", "mediapipe": "MediaPipe", "fastapi": "FastAPI", "nodejs": "Node.js",
    "react": "React", "nextjs": "Next.js", "vite": "Vite", "postgresql": "PostgreSQL", "mongodb": "MongoDB",
    "supabase": "Supabase", "neo4j": "Neo4j", "aws": "AWS", "azure": "Azure", "googlecloud": "Google Cloud",
    "vercel": "Vercel", "cloudflare": "Cloudflare", "docker": "Docker", "github": "GitHub",
}

CONTACTS = [  # file name, icon, label, handle, link
    ("linkedin", "linkedin", "LinkedIn", "Natchapon Thiradechanun",
     "https://www.linkedin.com/in/natchapon-thiradechanun-98b156386/"),
    ("email", "gmail", "Email", "codingaiaie@gmail.com", "mailto:codingaiaie@gmail.com"),
    ("instagram", "instagram", "Instagram", "@aie_noctenn_kim", "https://www.instagram.com/aie_noctenn_kim/"),
]

# ============================== text layout ==============================
_fonts = {}


def font(size, bold):
    key = (size, bold)
    if key not in _fonts:
        f = ImageFont.truetype("/System/Library/Fonts/SFNS.ttf", size)
        try:
            f.set_variation_by_name("Bold" if bold else "Regular")
        except Exception:
            pass
        _fonts[key] = f
    return _fonts[key]


def tw(text, size, bold=False):
    """Width in SF Pro, with headroom for Segoe UI / Arial on Windows and Linux."""
    return font(size, bold).getlength(text) * 1.07


def mw(text, size, ls=0.0):
    """Monospace width (SF Mono, Menlo and Consolas all advance ~0.61em)."""
    return len(text) * (size * 0.61 + ls)


STYLE = {"n": "", "b": f' fill="{INK}" font-weight="700"', "a": f' fill="{CYAN}" font-weight="700"'}


def tokens(s):
    """'**bold**' and '[[accent]]' markup -> [(word, style, space_before)]."""
    out, space = [], False
    for part in re.split(r"(\*\*.+?\*\*|\[\[.+?\]\])", s):
        st = "b" if part.startswith("**") else "a" if part.startswith("[[") else "n"
        for piece in re.split(r"( +)", part[2:-2] if st != "n" else part):
            if not piece:
                continue
            if piece.isspace():
                space = True
                continue
            out.append((piece, st, space and bool(out)))
            space = False
    return out


def wrap(s, size, width):
    lines, cur, cw = [], [], 0.0
    for w, st, sp in tokens(s):
        ww, gap = tw(w, size, st != "n"), (tw(" ", size) if sp and cur else 0)
        if cur and cw + gap + ww > width:
            lines.append(cur)
            cur, cw, gap = [], 0.0, 0
        cur.append((w, st, sp and bool(cur)))
        cw += gap + ww
    if cur:
        lines.append(cur)
    return lines


def para(s, x, y, size, lh, width, fill=TEXT):
    """Wrapped rich text. Returns (svg, baseline of the last line)."""
    lines = wrap(s, size, width)
    out = []
    for i, line in enumerate(lines):
        spans = "".join(f'<tspan{STYLE[st]}>{" " if sp else ""}{esc(w)}</tspan>' for w, st, sp in line)
        out.append(f'<text x="{x:.0f}" y="{y + i * lh:.0f}" font-family="{FONT}" font-size="{size}" fill="{fill}" '
                   f'style="white-space:pre">{spans}</text>')
    return "".join(out), y + (len(lines) - 1) * lh


# ============================== images ==============================
_uris = {}


def img_uri(path, height=None, quality=88):
    key = (path, height)
    if key not in _uris:
        im = Image.open(path)
        if height and im.height > height:
            im = im.resize((round(im.width * height / im.height), height), Image.LANCZOS)
        b = io.BytesIO()
        im.save(b, "WEBP", quality=quality, method=6)
        _uris[key] = "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()
    return _uris[key]


def icon(name, x, y, s):
    data = base64.b64encode((SRC / "icons" / f"{name}.svg").read_bytes()).decode()
    return f'<image x="{x:.0f}" y="{y:.0f}" width="{s}" height="{s}" href="data:image/svg+xml;base64,{data}"/>'


CAT = SRC / "mascot" / "cat.png"          # the GitHub avatar cat, background removed with rembg (u2net)
AVATAR = SRC / "mascot" / "avatar.jpg"


def cat(x, y, h):
    cw, ch = Image.open(CAT).size
    w = h * cw / ch
    return (f'<ellipse class="pulse" cx="{x + w * 0.45:.0f}" cy="{y + h * 0.5:.0f}" rx="{w * 0.75:.0f}" ry="{h * 0.55:.0f}" '
            f'fill="url(#halo)" style="animation-duration:6s"/>'
            f'<g class="bob"><image x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h}" href="{img_uri(CAT, 520)}"/></g>'), w


HALO = (f'<radialGradient id="halo"><stop offset="0" stop-color="{CYAN}" stop-opacity=".34"/>'
        f'<stop offset=".5" stop-color="{VIOLET}" stop-opacity=".12"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>')


# ============================== cards ==============================
def banner(m):
    W, X0, desk = m.W, m.X0, m is DESKTOP
    ns = 64 if desk else 60
    b = [f'<circle class="pulse" cx="{X0 + 6}" cy="{m.top - 6}" r="5.5" fill="{EMERALD}"/>'
         f'<text x="{X0 + 22}" y="{m.top}" font-family="{MONO}" font-size="{m.eb}" font-weight="700" letter-spacing="2.2" '
         f'fill="{MUTED}">{USER.upper()} · BANGKOK, TH</text>']
    y1 = m.top + ns + 24
    y2 = y1 + ns + 4
    for y, t, fill in ((y1, NAME[0], INK), (y2, NAME[1], "url(#ink)")):
        b.append(f'<text x="{X0 - 3}" y="{y}" font-family="{FONT}" font-size="{ns}" font-weight="800" letter-spacing="-2" '
                 f'fill="{fill}">{esc(t)}</text>')
    ry = y2 + 50
    b.append(f'<text x="{X0}" y="{ry}" font-family="{FONT}" font-size="{m.body + 3}" font-weight="700" fill="{TEXT}">'
             f'{esc(ROLE[0 if desk else 1])}</text>')
    cy, ch, fs = ry + 26, (46 if desk else 52), m.small + 1
    cw = 36 + tw(CHIP[0], fs, True) + 14 + mw(CHIP[1], fs - 3) + 24
    b.append(f'<rect x="{X0}" y="{cy}" width="{cw:.0f}" height="{ch}" rx="{ch / 2}" fill="{CYAN}" fill-opacity=".08" '
             f'stroke="{CYAN}" stroke-opacity=".38"/><circle cx="{X0 + 21}" cy="{cy + ch / 2}" r="4.5" fill="{CYAN}"/>'
             f'<text x="{X0 + 36}" y="{cy + ch / 2 + fs * 0.36:.0f}" font-family="{FONT}" font-size="{fs}" font-weight="700" '
             f'fill="{INK}">{esc(CHIP[0])}<tspan dx="14" font-family="{MONO}" font-size="{fs - 3}" font-weight="400" '
             f'fill="{MUTED}">{esc(CHIP[1])}</tspan></text>')

    # highlights: a column beside the name on desktop, a list under the chip on phones
    if desk:
        hx, hy, step, t1, t2 = 604, m.top, 58, 17, 15
        b.append(f'<line x1="574" y1="44" x2="574" y2="{400 - 44}" stroke="#fff" stroke-opacity=".08"/>')
    else:
        hx, hy, step, t1, t2 = X0, cy + ch + 70, 70, 23, 19
    b.append(f'<text x="{hx}" y="{hy}" font-family="{MONO}" font-size="{m.eb}" font-weight="700" letter-spacing="2.2" '
             f'fill="{CYAN}">HIGHLIGHTS</text>')
    y = hy + (46 if desk else 52)
    for title, sub in HIGHLIGHTS:
        b.append(f'<circle cx="{hx + 6}" cy="{y - t1 * 0.35:.0f}" r="4" fill="{CYAN}"/>'
                 f'<circle cx="{hx + 6}" cy="{y - t1 * 0.35:.0f}" r="9" fill="{CYAN}" fill-opacity=".18"/>'
                 f'<text x="{hx + 24}" y="{y}" font-family="{FONT}" font-size="{t1}" font-weight="700" fill="{INK}">{esc(title)}</text>'
                 f'<text x="{hx + 24}" y="{y + t2 + 7}" font-family="{FONT}" font-size="{t2}" fill="{MUTED}">{esc(sub)}</text>')
        y += step

    if desk:
        H, chh = 400, 296
    else:
        H, chh = y + 290, 300
        # focus tags fill the space left of the cat
        fx, fy = X0, y + 20
        for tag in FOCUS:
            w = mw(tag, 17) + 30
            if fx + w > W - 270:
                fx, fy = X0, fy + 54
            b.append(f'<rect x="{fx}" y="{fy}" width="{w:.0f}" height="40" rx="20" fill="{VIOLET}" fill-opacity=".1" '
                     f'stroke="{VIOLET}" stroke-opacity=".35"/><text x="{fx + 15}" y="{fy + 26}" font-family="{MONO}" '
                     f'font-size="17" fill="{TEXT}">{esc(tag)}</text>')
            fx += w + 12
    svg, w = cat(0, 0, chh)
    b.append(f'<g transform="translate({W - w + 8:.0f},{H - chh})">{svg}</g>')
    alt = f"{NAME[0]} {NAME[1].rstrip('.')}"
    return panel(W, H, "".join(b), f"{alt} – {ROLE[0]}", aurora=((0.15, 0.0), (0.9, 0.9)), defs=HALO)


GLYPHS = {
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
}
WORD = "NOCTENN"


def mix(c1, c2, t):
    a, b = (int(c1[i:i + 2], 16) for i in (1, 3, 5)), (int(c2[i:i + 2], 16) for i in (1, 3, 5))
    return "#" + "".join(f"{round(p + (q - p) * t):02x}" for p, q in zip(a, b))


def wordmark(m):
    """GitSkins-style dot-matrix name inside a terminal window."""
    W, X0, desk = m.W, m.X0, m is DESKTOP
    H, p, r = (262, 15, 5.2) if desk else (300, 12, 4.2)
    b = [f'<line x1="0" y1="58" x2="{W}" y2="58" stroke="#fff" stroke-opacity=".07"/>']
    for i, c in enumerate(("#ff5f57", "#febc2e", "#28c840")):
        b.append(f'<circle cx="{X0 + i * 22}" cy="30" r="6.5" fill="{c}"/>')
    b.append(f'<text x="{W / 2}" y="35" text-anchor="middle" font-family="{MONO}" font-size="{m.eb - 1}" fill="{DIM}">'
             f'{USER}@kmitl: ~</text>')
    py = 102
    b.append(f'<text x="{X0}" y="{py}" font-family="{MONO}" font-size="{m.eb + 3}" fill="{EMERALD}">$ '
             f'<tspan fill="{INK}">whoami</tspan></text>'
             f'<rect class="pulse" x="{X0 + mw("$ whoami ", m.eb + 3):.0f}" y="{py - m.eb}" width="10" height="{m.eb + 4}" '
             f'fill="{CYAN}" style="animation-duration:1.1s"/>')
    cols = len(WORD) * 6 - 1
    x0 = (W - cols * p) / 2 + p / 2
    y0 = py + (34 if desk else 36)
    for li, ch in enumerate(WORD):
        for row, bits in enumerate(GLYPHS[ch]):
            for k, bit in enumerate(bits):
                col = li * 6 + k
                cx, cyy = x0 + col * p, y0 + row * p
                if bit == "1":
                    b.append(f'<circle class="tw" style="animation-delay:{col * 0.08:.2f}s" cx="{cx:.1f}" cy="{cyy:.1f}" '
                             f'r="{r}" fill="{mix(CYAN, VIOLET, col / (cols - 1))}"/>')
                else:
                    b.append(f'<circle cx="{cx:.1f}" cy="{cyy:.1f}" r="{r * 0.45:.1f}" fill="#fff" fill-opacity=".035"/>')
    cap = "aka Natchapon · AI builder from Bangkok"
    if desk:
        b.append(f'<text x="{W - X0}" y="{py}" text-anchor="end" font-family="{MONO}" font-size="{m.eb}" fill="{DIM}">'
                 f'{esc(cap)}</text>')
    else:
        b.append(f'<text x="{W / 2}" y="{H - 30}" text-anchor="middle" font-family="{MONO}" font-size="{m.eb}" '
                 f'fill="{DIM}">{esc(cap)}</text>')
    return panel(W, H, "".join(b), "whoami: NOCTENN, aka Natchapon, AI builder from Bangkok",
                 aurora=((0.2, 0.2), (0.8, 0.9)))


def about(m):
    W, X0, desk = m.W, m.X0, m is DESKTOP
    TW = W - 2 * X0
    hd, hy = header(m, "01", "ABOUT_ME", ABOUT_HEADING, "")
    b = [hd]
    r = 46 if desk else 42
    ax, ay = W - X0 - r, hy - 22
    b.append(f'<clipPath id="av"><circle cx="{ax}" cy="{ay}" r="{r}"/></clipPath>'
             f'<circle cx="{ax}" cy="{ay}" r="{r + 9}" fill="{CYAN}" fill-opacity=".10"/>'
             f'<image x="{ax - r}" y="{ay - r}" width="{2 * r}" height="{2 * r}" clip-path="url(#av)" '
             f'href="{img_uri(AVATAR, 200, 84)}"/>'
             f'<circle cx="{ax}" cy="{ay}" r="{r}" fill="none" stroke="url(#ink)" stroke-width="3"/>')
    if desk:  # phones have no room beside the heading
        b.append(f'<text x="{ax - r - 18}" y="{ay + 5}" text-anchor="end" font-family="{MONO}" font-size="{m.eb}" '
                 f'fill="{MUTED}">@{USER}</text>')
    svg, y = para(ABOUT, X0, hy + m.lh + 26, m.body, m.lh, TW - (0 if desk else 0))
    b.append(svg)

    # feature card
    fy, pad = y + 36, 26
    title, tag, desc = FEATURE
    title_y = fy + pad + m.body + 2
    tag_y = title_y if desk else title_y + 34          # the tag sits right of the title on desktop, under it on phones
    dsvg, dend = para(desc, X0 + pad, tag_y + m.small + 18, m.small, m.slh, TW - 2 * pad, MUTED)
    fh = dend - fy + pad + 6
    b.append(f'<rect x="{X0}" y="{fy}" width="{TW}" height="{fh:.0f}" rx="18" fill="{TILE}" fill-opacity=".75" '
             f'stroke="{CYAN}" stroke-opacity=".22"/>'
             f'<rect x="{X0}" y="{fy + 18}" width="4" height="{fh - 36:.0f}" rx="2" fill="url(#ink)"/>'
             f'<text x="{X0 + pad}" y="{title_y}" font-family="{FONT}" font-size="{m.body + 3}" '
             f'font-weight="800" fill="{INK}">{esc(title)}</text>'
             f'<text x="{X0 + TW - pad if desk else X0 + pad}" y="{tag_y}" text-anchor="{"end" if desk else "start"}" '
             f'font-family="{MONO}" font-size="{m.eb}" font-weight="700" fill="{CYAN}">{esc(tag)}</text>')
    b.append(dsvg)
    y = fy + fh + 50

    for s in BULLETS:
        b.append(f'<circle cx="{X0 + 6}" cy="{y - m.body * 0.36:.0f}" r="3.6" fill="{CYAN}"/>')
        svg, y = para(s, X0 + 24, y, m.body - 1, m.lh - 2, TW - 24)
        b.append(svg)
        y += m.lh + 10

    # signal tiles
    cols = 4 if desk else 2
    gap, th = 16, (134 if desk else 158)
    tw_ = (TW - gap * (cols - 1)) / cols
    ty = y + 4
    for i, (label, value, sub, color, frac) in enumerate(SIGNAL):
        x = X0 + (i % cols) * (tw_ + gap)
        yy = ty + (i // cols) * (th + gap)
        b.append(tile_stat(round(x), round(yy), round(tw_), th, label, value, sub, color, frac, 34 if desk else 40))
    H = ty + ((len(SIGNAL) - 1) // cols + 1) * (th + gap) - gap + 44
    return panel(W, round(H), "".join(b), "About me", aurora=((0.05, 0.1), (0.95, 0.85)))


def award_item(x, y, w, tier, title, sub, m, desk):
    c = TIER[tier]
    ts, ss = (20, 16.5) if desk else (23, 19)
    tsvg, ty = para(f"**{title}**", x + 20, y, ts, ts + 8, w - 20, INK)
    ssvg, sy = para(sub, x + 20, ty + ss + 9, ss, ss + 8, w - 20, MUTED)
    bar = (f'<rect x="{x}" y="{y - ts + 1}" width="3.5" height="{sy - y + ts + 2:.0f}" rx="1.75" fill="{c}"/>'
           f'<rect x="{x - 3}" y="{y - ts + 1}" width="9.5" height="{sy - y + ts + 2:.0f}" rx="4" fill="{c}" fill-opacity=".12"/>')
    return bar + tsvg + ssvg, sy


def group_label(x, y, text, m):
    return (f'<circle cx="{x + 4}" cy="{y - 5}" r="4" fill="{CYAN}"/>'
            f'<text x="{x + 16}" y="{y}" font-family="{MONO}" font-size="{m.eb - 1}" font-weight="700" letter-spacing="2.2" '
            f'fill="{CYAN}">{esc(text)}</text>')


def awards(m):
    W, X0, desk = m.W, m.X0, m is DESKTOP
    TW = W - 2 * X0
    hd, hy = header(m, "02", "TRACK_RECORD", "Awards & Competitions", "")
    b = [hd]
    s, gap = (34, 16) if desk else (36, 18)
    if desk:
        lx = W - X0 - len(ORGS) * (s + gap) + gap
        ly = hy - s + 4
        b.append(f'<text x="{W - X0}" y="{m.top}" text-anchor="end" font-family="{MONO}" font-size="{m.eb - 2}" '
                 f'letter-spacing="1.5" fill="{DIM}">ORGANIZERS &amp; PARTNERS</text>')
    else:
        lx, ly = X0, hy + 30
    for i, n in enumerate(ORGS):
        b.append(icon(n, lx + i * (s + gap), ly, s))
    y0 = hy + (62 if desk else 30 + s + 62)

    def column(x, w, groups, y):
        for gname, items in groups:
            b.append(group_label(x, y, gname, m))
            y += 46 if desk else 54
            for tier, title, sub in items:
                svg, y = award_item(x, y, w, tier, title, sub, m, desk)
                b.append(svg)
                y += 46 if desk else 54
            y += 14
        return y

    if desk:
        cw = (TW - 56) / 2
        e1 = column(X0, cw, [AWARDS[0], AWARDS[2]], y0)          # hackathons + robotics
        e2 = column(X0 + cw + 56, cw, [AWARDS[1], AWARDS[3]], y0)  # kaggle + programs
        y = max(e1, e2)
    else:
        y = column(X0, TW, AWARDS, y0)
    b.append(f'<line x1="{X0}" y1="{y - 24}" x2="{W - X0}" y2="{y - 24}" stroke="#fff" stroke-opacity=".07"/>')
    b.append(f'<text x="{X0}" y="{y + 10}" font-family="{MONO}" font-size="{m.eb - 1}" font-weight="700" letter-spacing="2.2" '
             f'fill="{DIM}">ALSO COMPETED</text>')
    # colour legend: shares the ALSO COMPETED row on desktop, gets its own row on phones
    lgx, ly = W - X0, (y if desk else y + 42)
    for tier, label in reversed((("place", "placed"), ("final", "finalist / ranked"), ("select", "selected"))):
        lgx -= mw(label, m.eb - 2) + 22
        b.append(f'<circle cx="{lgx + 5}" cy="{ly + 5}" r="5" fill="{TIER[tier]}"/>'
                 f'<text x="{lgx + 16}" y="{ly + 10}" font-family="{MONO}" font-size="{m.eb - 2}" fill="{MUTED}">{label}</text>')
        lgx -= 14
    y = ly
    svg, y = para(ALSO, X0, y + 44, m.small, m.slh, TW, MUTED)
    b.append(svg)
    return panel(W, round(y + 44), "".join(b), "Awards and competitions", aurora=((0.9, 0.05), (0.1, 0.95)))


def ring(cx, cy, r, frac, value, label, color, vs, ls):
    c = 2 * 3.14159265 * r
    off = c * (1 - frac)
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#fff" stroke-opacity=".08" stroke-width="7"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{color}" stroke-width="7" stroke-linecap="round" '
            f'stroke-dasharray="{c:.1f}" stroke-dashoffset="{off:.1f}" transform="rotate(-90 {cx} {cy})">'
            f'<animate attributeName="stroke-dashoffset" from="{c:.1f}" to="{off:.1f}" dur="1.6s" fill="freeze"/></circle>'
            f'<text x="{cx}" y="{cy + vs * 0.18:.0f}" text-anchor="middle" font-family="{FONT}" font-size="{vs}" '
            f'font-weight="800" fill="{INK}">{esc(value)}</text>'
            f'<text x="{cx}" y="{cy + vs * 0.18 + ls + 5:.0f}" text-anchor="middle" font-family="{MONO}" font-size="{ls}" '
            f'fill="{MUTED}">{esc(label)}</text>')


def project_card(x, y, w, p, m, desk, h=None):
    repo, title, tag, desc, stack, frac, value, label, color = p
    pad = 24
    ts, gs, ds, dl, ss, rr = (24, 13, 17, 25.5, 13.5, 40) if desk else (27, 15, 20, 29, 16, 44)
    b = [f'<text x="{x + pad}" y="{y + 32}" font-family="{MONO}" font-size="{ss}" fill="{DIM}">▸ {USER}/{esc(repo)}</text>'
         f'<circle class="pulse" cx="{x + w - pad - 4}" cy="{y + 28}" r="4.5" fill="{color}"/>'
         f'<line x1="{x}" y1="{y + 48}" x2="{x + w}" y2="{y + 48}" stroke="#fff" stroke-opacity=".07"/>']
    cx, cy = x + w - pad - rr - 4, y + 64 + rr + 4
    b.append(ring(cx, cy, rr, frac, value, label, color, 17 if desk else 19, 11.5 if desk else 12.5))
    b.append(f'<text x="{x + pad}" y="{y + 92}" font-family="{FONT}" font-size="{ts}" font-weight="800" letter-spacing="-.4" '
             f'fill="{INK}">{esc(title)}</text>'
             f'<text x="{x + pad}" y="{y + 92 + gs + 14}" font-family="{MONO}" font-size="{gs}" font-weight="700" '
             f'letter-spacing="1.1" fill="{color}">{esc(tag)}</text>')
    dsvg, dy = para(desc, x + pad, cy + rr + 34, ds, dl, w - 2 * pad, MUTED)
    b.append(dsvg)
    sy = dy + dl + 12
    b.append(f'<text x="{x + pad}" y="{sy}" font-family="{MONO}" font-size="{ss}" fill="{TEXT}">{esc(stack)}</text>')
    nat = sy - y + 26
    hh = h or nat
    frame = (f'<rect x="{x}" y="{y}" width="{w}" height="{hh:.0f}" rx="18" fill="{TILE}" fill-opacity=".72" '
             f'stroke="{color}" stroke-opacity=".25"/>')
    return frame + "".join(b), nat


def projects(m):
    W, X0, desk = m.W, m.X0, m is DESKTOP
    TW = W - 2 * X0
    hd, hy = header(m, "03", "FEATURED_WORK", "Things I've Built", f"~/projects --all ({len(PROJECTS)})")
    b = [hd]
    cols, gap = (2, 24) if desk else (1, 22)
    cw = (TW - gap * (cols - 1)) / cols
    y = hy + 40
    for i in range(0, len(PROJECTS), cols):
        row = PROJECTS[i:i + cols]
        hs = [project_card(0, 0, cw, p, m, desk)[1] for p in row]
        h = max(hs)
        for j, p in enumerate(row):
            b.append(project_card(round(X0 + j * (cw + gap)), round(y), round(cw), p, m, desk, h)[0])
        y += h + gap
    return panel(W, round(y - gap + 44), "".join(b), "Featured projects", aurora=((0.05, 0.3), (0.95, 0.8)))


def stack(m):
    W, X0, desk = m.W, m.X0, m is DESKTOP
    TW = W - 2 * X0
    hd, hy = header(m, "05", "TECH_STACK", "What I Build With", "~/stack --verbose")
    b = [hd]
    ts, isz, gap, cs = (54, 32, 12, 14) if desk else (62, 36, 12, 17)
    sx = X0 + 220 if desk else X0
    right = W - X0
    y = hy + 48
    for label, items in STACK:
        if desk:
            ly = y + ts / 2 + 5
        else:
            b.append(f'<text x="{X0}" y="{y + 14}" font-family="{MONO}" font-size="{m.eb}" font-weight="700" '
                     f'letter-spacing="2.2" fill="{CYAN}">{esc(label.upper())}</text>')
            y += 34
        x, top = sx, y
        for it in items:
            w = mw(it[1:], cs) + 30 if it.startswith("#") else ts
            if x + w > right:
                x, y = sx, y + ts + gap
            if it.startswith("#"):
                ch = 36 if desk else 42
                b.append(f'<rect x="{x:.0f}" y="{y + (ts - ch) / 2:.0f}" width="{w:.0f}" height="{ch}" rx="{ch / 2}" '
                         f'fill="#fff" fill-opacity=".03" stroke="#fff" stroke-opacity=".13"/>'
                         f'<text x="{x + 15:.0f}" y="{y + ts / 2 + cs * 0.36:.0f}" font-family="{MONO}" font-size="{cs}" '
                         f'fill="{TEXT}">{esc(it[1:])}</text>')
            else:
                b.append(f'<rect x="{x:.0f}" y="{y}" width="{ts}" height="{ts}" rx="14" fill="{TILE}" fill-opacity=".85" '
                         f'stroke="#fff" stroke-opacity=".09"/>' + icon(it, x + (ts - isz) / 2, y + (ts - isz) / 2, isz))
            x += w + gap
        if desk:
            b.append(f'<text x="{X0}" y="{(top + y + ts) / 2 + 5:.0f}" font-family="{MONO}" font-size="{m.eb}" '
                     f'font-weight="700" letter-spacing="2.2" fill="{TEXT}">{esc(label.upper())}</text>')
        y += ts + (26 if desk else 34)
        b.append(f'<line x1="{X0}" y1="{y - 13}" x2="{W - X0}" y2="{y - 13}" stroke="#fff" stroke-opacity=".05"/>')
    b.pop()  # no divider after the last row
    return panel(W, round(y + 18), "".join(b), "Tech stack", aurora=((0.9, 0.1), (0.1, 0.9)))


def contact(ic, label, handle):
    H, fs, hs = 64, 19, 15
    W = round(22 + 30 + 14 + tw(label, fs, True) + 12 + mw(handle, hs) + 26)
    body = (icon(ic, 22, 17, 30) +
            f'<text x="66" y="{H / 2 + fs * 0.36:.0f}" font-family="{FONT}" font-size="{fs}" font-weight="700" fill="{INK}">'
            f'{esc(label)}<tspan dx="12" font-family="{MONO}" font-size="{hs}" font-weight="400" fill="{MUTED}">'
            f'{esc(handle)}</tspan></text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
            f'aria-label="{esc(label)}: {esc(handle)}"><title>{esc(label)}: {esc(handle)}</title>'
            f'<defs><linearGradient id="e" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity=".6"/>'
            f'<stop offset="1" stop-color="{VIOLET}" stop-opacity=".6"/></linearGradient></defs>'
            f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="{H / 2 - 1}" fill="#0b1224" stroke="url(#e)" '
            f'stroke-width="1.5"/>{body}</svg>')


# ============================== README ==============================
def pic(name, alt, src=None, msrc=None, href=None):
    src = src or f"assets/{name}.svg"
    msrc = msrc or f"{RAW}/main/assets/m/{name}.svg"
    img = (f'  <picture>\n    <source media="(max-width: 700px)" srcset="{msrc}" />\n'
           f'    <img src="{src}" width="100%" alt="{esc(alt)}" />\n  </picture>')
    if href:
        img = f'  <a href="{href}">\n{img}\n  </a>'
    return f'<p align="center">\n{img}\n</p>\n'


def readme():
    full = f"{NAME[0]} {NAME[1].rstrip('.')}"
    awards_alt = "Awards and competitions: " + "; ".join(f"{t} – {s}" for _, items in AWARDS for _, t, s in items)
    proj_alt = "Featured projects: " + "; ".join(f"{p[1]} ({p[2]}): {p[3].rstrip('.')}" for p in PROJECTS)
    stack_alt = "Tech stack. " + "; ".join(f"{l}: " + ", ".join(NAMES.get(i, i.lstrip("#")) for i in its)
                                           for l, its in STACK)
    links = " &#183; ".join(f'<a href="https://github.com/{USER}/{r}"><b>{esc(t)}</b></a>'
                            for r, t in [(p[0], p[1]) for p in PROJECTS] + MORE_LINKS)
    contacts = "\n".join(f'  <a href="{href}"><img src="assets/contact-{f}.svg" height="52" alt="{esc(l)}: {esc(h)}" /></a>'
                         for f, _, l, h, href in CONTACTS)
    return (
        "<!-- Generated by scripts/build.py: edit the CONTENT section there, then run `python3 scripts/build.py`. -->\n"
        + pic("banner", f"{full}, {ROLE[0]}. Highlights: " + "; ".join(f"{a} – {b}" for a, b in HIGHLIGHTS))
        + pic("wordmark", "whoami: NOCTENN, aka Natchapon, AI builder from Bangkok")
        + pic("about", f"{ABOUT_HEADING} " + re.sub(r"\*\*|\[\[|\]\]", "", ABOUT + " " + " ".join(BULLETS)))
        + pic("awards", awards_alt)
        + pic("projects", proj_alt)
        + f'<p align="center">{links}</p>\n\n'
        + pic("activity", "GitHub activity: contributions over the last year, repositories, stars and languages, refreshed every 6 hours",
              src=f"{RAW}/output/activity.svg", msrc=f"{RAW}/output/activity-m.svg")
        + pic("stack", stack_alt)
        + f'<p align="center">\n{contacts}\n</p>\n')


def main():
    cards = {"banner": banner, "wordmark": wordmark, "about": about, "awards": awards, "projects": projects,
             "stack": stack}
    for m, d in ((DESKTOP, "assets"), (MOBILE, "assets/m")):
        (REPO / d).mkdir(parents=True, exist_ok=True)
        for name, fn in cards.items():
            (REPO / d / f"{name}.svg").write_text(fn(m))
    for f, ic, label, handle, _ in CONTACTS:
        (REPO / "assets" / f"contact-{f}.svg").write_text(contact(ic, label, handle))
    (REPO / "README.md").write_text(readme())
    for p in sorted((REPO / "assets").rglob("*.svg")):
        assert p.read_text().count("<svg") >= 1 and "None" not in p.read_text(), p
        print(f"{p.relative_to(REPO)}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
