"""Builds every card in assets/ (desktop) and assets/m/ (phone), plus README.md.

Run from anywhere:  python3 scripts/build.py      (needs Pillow; macOS for SF Pro text metrics)
All wording lives in the CONTENT section below: edit it there and re-run.
The live activity card is drawn separately by scripts/activity.py (GitHub Action).
"""
import base64, io, re
from pathlib import Path
from PIL import Image, ImageFont
from theme import (USER, RAW, FONT, MONO, INK, TEXT, MUTED, DIM, CYAN, VIOLET, EMERALD, AMBER, PINK, SKY, TILE,
                   DESKTOP, MOBILE, esc, panel, header)

REPO = Path(__file__).resolve().parent.parent
SRC = REPO / "scripts" / "src"

# ============================== CONTENT (from the CV) ==============================
NAME = ("Natchapon", "Thiradechanun.")
ROLE = ("Applied AI Builder · Computer Science @ KMITL", "Applied AI Builder · CS @ KMITL")
CHIP = ("google", "Google Student Ambassador", "Batch 2")   # icon, title, tag
FOCUS = ["LLM & RAG", "Computer Vision", "Agentic AI", "Kaggle"]
HIGHLIGHTS = [  # event, result, tier (colour, see TIER)
    ("Microsoft AI Hackathon 2026", "4th Place · Honorable Mention", "place"),
    ("BDI Open Hackathon 2026", "Top 21 Finalist", "final"),
    ("Kaggle RSNA Knee MRI 2026", "Rank 880 of 6,629", "final"),
    ("CARC Drone Competition 2025", "4th Place", "place"),
]

# About = who I am, what I work on, what I'm doing now. Results live with the projects and awards.
ABOUT_HEADING = "Hey, I'm Natchapon."
ABOUT = ("I'm a **Computer Science** student at **KMITL** who builds practical AI systems from data to deployment: "
         "[[LLM & RAG pipelines]], [[computer vision]] and [[agentic workflows]] with human approval gates. "
         "I work hands-on with **open-weight and foundation models**: fine-tuning, quantizing, serving them "
         "locally and benchmarking them against API models, then getting them out of the notebook and into a "
         "product people can actually use.")
PILLARS = [  # what I work on: title, description, color
    ("Open-Weight Models", "Foundation LLMs and VLMs: pre- and post-training, LoRA / QLoRA, quantization and "
     "local serving with vLLM, Ollama and MLX", CYAN),
    ("RAG & Agents", "Hybrid retrieval with rerankers, multi-agent workflows, MCP tools and human approval gates",
     EMERALD),
    ("Computer Vision", "Detection, segmentation, depth and medical imaging, from YOLO to VLMs", VIOLET),
]
NOW = [
    "**B.Sc. Computer Science**, King Mongkut's Institute of Technology Ladkrabang (2025 – 2029)",
    "Currently building **agentic AI systems** with open-weight and API models: flood intelligence, "
    "factory digital twins and walking assistants",
    "Competing in **AI Thailand Hackathon 2026** at Chulalongkorn University as a Top 30 finalist",
    "Ask me about **RAG**, **fine-tuning open-weight models**, **multi-agent systems** or **Kaggle**",
]

EXPERIENCE = [  # logo (icon name, or "#AB" for a monogram), role, organisation, dates, details
    ("google", "Google Student Ambassador · Batch 2", "Google Thailand", "Sep 2026", [
        "Selected for the program and completed its missions",
        "Built **Aegis-One**, an interactive smart-helmet concept site that simulates environment readings, "
        "impact alerts and an emergency response for industrial workers",
        "Built an AI project for the program's video content",
    ]),
    ("#SAI", "Super AI Engineer · Season 6", "AIAT × SuperAI", "Mar – Apr 2026", [
        "Completed **4 baselines across 5 domains** in Level 1: NLP, tabular ML and computer vision",
        "FahMai RAG Challenge: Hybrid RAG with bge-m3 embeddings and bge-reranker-v2-m3 on the OpenThaiGPT API",
        "Election-document OCR challenge (MP election 2026): built the pipeline on Typhoon OCR",
    ]),
    ("#KU", "Robotics & AI Teaching Assistant", "Kasetsart University · 10-week internship", "Nov 2024 – Feb 2025", [
        "Guided students building robots from 3D-printed bodies and hardware, programmed in Python and C++",
        "Taught them to add computer vision and machine learning to their robots",
    ]),
]
TRAINING = "LLM continued pre-training & fine-tuning bootcamp · NECTEC"

TIER = {"place": AMBER, "final": CYAN, "select": VIOLET}
AWARDS = [
    ("AI & DATA HACKATHONS", [  # tier, event, result, organiser
        ("place", "Microsoft AI Engineering Skills & Hackathon for Employment 2026",
         "4th Place · Honorable Mention", "AIAT × Microsoft · Best AI Solution"),
        ("final", "BDI Open Hackathon 2026", "Top 21 Finalist", "Big Data Institute, AWS & OGP Singapore"),
        ("final", "AI Thailand Hackathon 2026", "Top 30 Finalist · in progress", "Chulalongkorn University"),
        ("select", "OpenAI × Sea Hackathon 2026", "Selected · 40 teams", "Sea (Thailand) × OpenAI · Shopee"),
        ("select", "Cyber Warrior Hackathon", "Selected · 40 teams", "KMUTT"),
    ]),
    ("ML CHALLENGES", [
        ("final", "RSNA Knee Abnormality Detection AI Challenge 2026", "Rank 880 of 6,629",
         "Kaggle · 2.5D ConvNeXt-T, 0.873 OOF macro AUC"),
        ("place", "FahMai RAG Challenge", "Private score 0.90", "Super AI Engineer Season 6 · Hybrid RAG"),
    ]),
    ("ROBOTICS & SPACE", [
        ("place", "CARC Drone Competition 2025", "4th Place", "GAMMACO"),
        ("final", "4th Kibo Robot Programming Challenge 2024", "19th Place", "JAXA"),
    ]),
]
ALSO = ("KBTG × Samsung Hackathon  ·  Yes Talent Gen AI Hackathon 2025 (Mitr Phol)  ·  "
        "U-Hackathon 2026, AI Track (FLOW Summit)  ·  AI Thailand Benchmark 2026")
ORGS = ["microsoft", "bdi", "aws", "openai", "shopee", "kaggle"]

# Projects = things I built and shipped. Challenge entries (Kaggle, FahMai) are under Awards instead.
PROJECTS = [  # repo, title, event tag, description, stack, ring fill, ring value, ring label, color
    ("floodtir", "Floodtir", "BDI OPEN HACKATHON 2026 · TOP 21",
     "Flood intelligence for Bangkok: fuses water-level, rainfall, drainage and citizen reports into one "
     "situation model, estimates flood depth from photos and keeps dispatch behind a human approval gate.",
     "FastAPI · PostGIS · YOLOE · SAM3 · ThaiLLM", 0.78, "−78%", "params", CYAN),
    ("smart-factory-TwinOpsAI-Demo", "SmartFactory TwinOps AI", "MICROSOFT AI HACKATHON 2026 · 4TH",
     "Agentic digital twin for predictive maintenance. Six agents read PLC, SCADA and energy telemetry, "
     "flag anomalies and draft SOP-grounded work orders for human review.",
     "Azure Digital Twins · IoT Hub · Fabric · FastAPI", 0.9856, "98.6%", "accuracy", EMERALD),
    ("WalkWe", "WalkWe", "OPENAI × SEA HACKATHON 2026",
     "Agentic walking assistant. Intent, Planner, Critic and Companion agents plan shaded, well-lit routes "
     "and check every suggestion against the same route evidence.",
     "GPT · MCP server · ElevenLabs · Node.js", 1.0, "33/33", "tests", SKY),
    ("U-Hackathon", "U-Guard", "U-HACKATHON 2026 · AI TRACK",
     "Risk-checking layer for U-Bot: scores token-unlock supply risk from 0 to 100 before a buy or hold, "
     "explains it in Thai or English and asks before acting.",
     "Qwen · MCP · TypeScript · ElevenLabs", 1.0, "33/33", "tests", PINK),
]
MORE_LINKS = [("aegis-one-smart-helmet", "Aegis-One Helmet"), ("rsna-knee-solo", "Knee MRI (Kaggle)"),
              ("Super-AI-EngineerSS6", "Super AI SS6")]

# Models I have used hands-on (from the CV and the projects above). logo: icon name or None.
MODEL_USE = ["Continued pre-training", "Post-training", "LoRA / QLoRA fine-tuning", "Quantization",
             "Local serving · vLLM, Ollama, MLX", "Zero-shot evaluation", "RAG & tool use"]
MODEL_GROUPS = [  # group, [(logo, model, what I used it for, "open" | "api")]
    ("Language", [
        (None, "ThaiLLM 30B", "fine-tuned + quantized", "open"),
        ("qwen", "Qwen", "agent orchestrator", "open"),
        (None, "OpenThaiGPT", "Thai RAG", "open"),
        ("openai", "GPT", "agent roles + voice", "api"),
    ]),
    ("Vision & VLM", [
        ("gemma", "Gemma 4 E4B", "VLM", "open"),
        ("qwen", "Qwen3.5-4B", "VLM", "open"),
        ("gemini", "Gemini 2.5 Flash", "VLM", "api"),
        ("meta", "SAM 3", "segmentation", "open"),
        ("bytedance", "Depth Anything V2", "depth", "open"),
        ("ultralytics", "YOLOE · YOLO11 · YOLO26", "detection", "open"),
        ("meta", "ConvNeXt-T", "medical imaging", "open"),
    ]),
    ("RAG · OCR · Voice", [
        ("baai", "bge-m3", "embeddings", "open"),
        ("baai", "bge-reranker-v2-m3", "reranking", "open"),
        (None, "Typhoon OCR", "document OCR", "open"),
        ("elevenlabs", "ElevenLabs", "TTS", "api"),
    ]),
]
BENCH = ("ZERO-SHOT FLOOD DEPTH FROM PHOTOS · MAE (CM), LOWER IS BETTER",
         "10 Thai flood photos checked against readings from 248 water-level stations · Floodtir. "
         "FAHRPF = YOLOE-26s + SAM3 + Depth Anything V2-Small, about 78% fewer parameters than the 4B models.",
         [("Gemma 4 E4B", 10.37, "open", "4B"), ("Gemini 2.5 Flash", 15.53, "api", "API"),
          ("FAHRPF pipeline", 16.01, "pipe", "0.89B"), ("Qwen3.5-4B", 19.97, "open", "4B")])
KIND = {"open": EMERALD, "api": VIOLET, "pipe": CYAN}

STACK = [  # icon names from scripts/src/icons, or "#Text" for a tool without a logo
    ("Languages", ["python", "javascript", "typescript", "html5", "css3", "cplusplus", "sql"]),
    ("ML & Data", ["pytorch", "tensorflow", "scikitlearn", "jupyter", "kaggle",
                   "#XGBoost", "#LightGBM", "#CatBoost", "#AutoGluon"]),
    ("LLM & Agents", ["huggingface", "langchain", "langgraph", "llamaindex", "vllm", "ollama", "unsloth", "#MLX"]),
    ("Vision", ["opencv", "ultralytics", "mediapipe", "#SAM", "#Depth Anything", "#Typhoon OCR", "#VLMs"]),
    ("Web & Backend", ["fastapi", "nodejs", "react", "nextjs", "vite"]),
    ("Databases", ["postgresql", "mongodb", "supabase", "neo4j"]),
    ("Cloud & Tools", ["aws", "azure", "googlecloud", "vercel", "cloudflare", "docker", "github", "gitlab"]),
]

NAMES = {  # display names for the icon files, used in the README alt text
    "python": "Python", "javascript": "JavaScript", "typescript": "TypeScript", "html5": "HTML5", "css3": "CSS3",
    "cplusplus": "C++", "sql": "SQL", "pytorch": "PyTorch", "tensorflow": "TensorFlow", "scikitlearn": "scikit-learn",
    "jupyter": "Jupyter", "kaggle": "Kaggle", "huggingface": "Hugging Face", "langchain": "LangChain",
    "langgraph": "LangGraph", "llamaindex": "LlamaIndex", "vllm": "vLLM", "ollama": "Ollama", "unsloth": "Unsloth",
    "openai": "OpenAI", "gemini": "Gemini", "qwen": "Qwen", "elevenlabs": "ElevenLabs", "opencv": "OpenCV",
    "ultralytics": "Ultralytics YOLO", "mediapipe": "MediaPipe", "fastapi": "FastAPI", "nodejs": "Node.js",
    "react": "React", "nextjs": "Next.js", "vite": "Vite", "postgresql": "PostgreSQL", "mongodb": "MongoDB",
    "supabase": "Supabase", "neo4j": "Neo4j", "aws": "AWS", "azure": "Azure", "googlecloud": "Google Cloud",
    "vercel": "Vercel", "cloudflare": "Cloudflare", "docker": "Docker", "github": "GitHub", "gitlab": "GitLab",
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
        # axes: width, optical size, grade, weight. Browsers pick the optical size from the font size,
        # and small sizes are noticeably wider than the default (28), so match it.
        f.set_variation_by_axes([100, min(max(size, 17), 96), 400, 700 if bold else 400])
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
    """A logo from scripts/src/icons: name.svg, or name.png for logos only available as images."""
    f = SRC / "icons" / f"{name}.svg"
    mime = "image/svg+xml"
    if not f.exists():
        f, mime = SRC / "icons" / f"{name}.png", "image/png"
    data = base64.b64encode(f.read_bytes()).decode()
    return f'<image x="{x:.0f}" y="{y:.0f}" width="{s}" height="{s}" href="data:{mime};base64,{data}"/>'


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
             f'{esc(ROLE[1])}</text>')   # the short form fits beside the highlights column
    cy, ch, fs = ry + 26, (46 if desk else 52), m.small + 1
    ic, title, tag = CHIP
    isz = 22 if desk else 26
    cw = 16 + isz + 12 + tw(title, fs, True) + 14 + mw(tag, fs - 3) + 24
    b.append(f'<rect x="{X0}" y="{cy}" width="{cw:.0f}" height="{ch}" rx="{ch / 2}" fill="#fff" fill-opacity=".06" '
             f'stroke="#fff" stroke-opacity=".18"/>' + icon(ic, X0 + 16, cy + (ch - isz) / 2, isz) +
             f'<text x="{X0 + 16 + isz + 12}" y="{cy + ch / 2 + fs * 0.36:.0f}" font-family="{FONT}" font-size="{fs}" '
             f'font-weight="700" fill="{INK}">{esc(title)}<tspan dx="14" font-family="{MONO}" font-size="{fs - 3}" '
             f'font-weight="400" fill="{MUTED}">{esc(tag)}</tspan></text>')

    # highlights: a column beside the name on desktop, a list under the chip on phones
    if desk:
        hx, hy, step, t1, t2 = 604, m.top, 62, 19, 16
        b.append(f'<line x1="574" y1="44" x2="574" y2="{400 - 44}" stroke="#fff" stroke-opacity=".08"/>')
    else:
        hx, hy, step, t1, t2 = X0, cy + ch + 70, 72, 24, 20
    b.append(f'<text x="{hx}" y="{hy}" font-family="{MONO}" font-size="{m.eb}" font-weight="700" letter-spacing="2.2" '
             f'fill="{CYAN}">HIGHLIGHTS</text>')
    y = hy + (46 if desk else 52)
    for title, sub, tier in HIGHLIGHTS:
        c = TIER[tier]
        b.append(f'<circle cx="{hx + 6}" cy="{y - t1 * 0.35:.0f}" r="4" fill="{c}"/>'
                 f'<circle cx="{hx + 6}" cy="{y - t1 * 0.35:.0f}" r="9" fill="{c}" fill-opacity=".18"/>'
                 f'<text x="{hx + 24}" y="{y}" font-family="{FONT}" font-size="{t1}" font-weight="700" fill="{INK}">{esc(title)}</text>'
                 f'<text x="{hx + 24}" y="{y + t2 + 8}" font-family="{FONT}" font-size="{t2}" font-weight="600" fill="{c}">'
                 f'{esc(sub)}</text>')
        y += step

    if desk:
        H, chh = 400, 276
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

    # what I work on: three pillars
    y += 44
    cols, gap, pad = (3 if desk else 1), 16, 22
    pw = (TW - gap * (cols - 1)) / cols
    tiles = []
    for i, (title, desc, color) in enumerate(PILLARS):
        dsvg, dend = para(desc, 0, 0, m.small, m.slh, pw - 2 * pad, MUTED)
        tiles.append((title, desc, color, 56 + m.small + 14 + dend + 26))   # title row + text + padding
    for i in range(0, len(tiles), cols):
        row = tiles[i:i + cols]
        h = max(t[3] for t in row)
        for j, (title, desc, color, _) in enumerate(row):
            x = X0 + j * (pw + gap)
            b.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="{pw:.0f}" height="{h:.0f}" rx="16" fill="{TILE}" '
                     f'fill-opacity=".72" stroke="{color}" stroke-opacity=".28"/>'
                     f'<rect x="{x + pad:.0f}" y="{y + 22:.0f}" width="26" height="4" rx="2" fill="{color}"/>'
                     f'<text x="{x + pad:.0f}" y="{y + 56:.0f}" font-family="{FONT}" font-size="{m.body + 1}" '
                     f'font-weight="800" fill="{INK}">{esc(title)}</text>')
            b.append(para(desc, x + pad, y + 56 + m.small + 14, m.small, m.slh, pw - 2 * pad, MUTED)[0])
        y += h + gap
    y += 40

    # what I'm doing now
    b.append(f'<text x="{X0}" y="{y}" font-family="{MONO}" font-size="{m.eb - 1}" font-weight="700" '
             f'letter-spacing="2.2" fill="{CYAN}">RIGHT NOW</text>')
    y += m.lh + 12
    for s_ in NOW:
        b.append(f'<circle cx="{X0 + 6}" cy="{y - m.body * 0.36:.0f}" r="3.6" fill="{CYAN}"/>')
        svg, y = para(s_, X0 + 24, y, m.body - 1, m.lh - 2, TW - 24)
        b.append(svg)
        y += m.lh + 10
    return panel(W, round(y - m.lh + 34), "".join(b), "About me", aurora=((0.05, 0.1), (0.95, 0.85)))


LABEL_COL = 224   # desktop width of the row-label column in the models and stack cards


def logo_tile(name, x, y, s):
    """A rounded tile holding a real logo, or a monogram ("#KU") for organisations without one in the set."""
    out = (f'<rect x="{x:.0f}" y="{y:.0f}" width="{s}" height="{s}" rx="{s * 0.26:.0f}" fill="{TILE}" '
           f'fill-opacity=".95" stroke="#fff" stroke-opacity=".14"/>')
    if name.startswith("#"):
        t = name[1:]
        fs = s * (0.32 if len(t) > 2 else 0.4)
        return out + (f'<text x="{x + s / 2:.0f}" y="{y + s / 2 + fs * 0.36:.0f}" text-anchor="middle" font-family="{MONO}" '
                      f'font-size="{fs:.0f}" font-weight="700" fill="url(#ink)">{esc(t)}</text>')
    pad = round(s * 0.2)
    return out + icon(name, x + pad, y + pad, s - 2 * pad)


def experience(m):
    """CV-style timeline: dates | rail | logo + role, organisation and what I did."""
    W, X0, desk = m.W, m.X0, m is DESKTOP
    hd, hy = header(m, "02", "EXPERIENCE", "Experience", "~/experience --recent")
    b = [hd]
    lx = X0 + (210 if desk else 9)           # timeline rail
    cx = lx + (34 if desk else 30)           # logo tile
    s = 52 if desk else 56
    tx = cx + s + 18                         # role / organisation
    bx = tx if desk else cx                  # details (full width under the logo on phones)
    rs = m.body + 3
    y = hy + 74
    dots = []
    for logo, role, org, dates, details in EXPERIENCE:
        dots.append(y - rs * 0.35)
        b.append(logo_tile(logo, cx, y - rs - 4, s))
        rsvg, ry = para(f"**{role}**", tx, y, rs, rs + 8, W - X0 - tx, INK)
        b.append(rsvg)
        oy = ry + m.eb + 13
        b.append(f'<text x="{tx}" y="{oy}" font-family="{MONO}" font-size="{m.eb}" fill="{CYAN}">{esc(org)}</text>')
        if desk:
            b.append(f'<text x="{lx - 28}" y="{y}" text-anchor="end" font-family="{MONO}" font-size="{m.eb}" '
                     f'fill="{TEXT}">{esc(dates)}</text>')
        else:
            oy += m.eb + 12
            b.append(f'<text x="{tx}" y="{oy}" font-family="{MONO}" font-size="{m.eb}" fill="{DIM}">{esc(dates)}</text>')
        y = max(oy, y - rs - 4 + s) + m.small + 22
        for d in details:
            b.append(f'<circle cx="{bx + 4}" cy="{y - m.small * 0.36:.0f}" r="3" fill="{MUTED}"/>')
            svg, y = para(d, bx + 20, y, m.small, m.slh, W - X0 - bx - 20, TEXT)
            b.append(svg)
            y += m.slh + 6
        y += 56
    rail = (f'<rect x="{lx - 1}" y="{dots[0]:.0f}" width="2" height="{dots[-1] - dots[0]:.0f}" fill="url(#ink)" '
            f'fill-opacity=".6"/>')
    for i, d in enumerate(dots):
        rail += (f'<circle cx="{lx}" cy="{d:.0f}" r="8" fill="#0b1224" stroke="{CYAN if i == 0 else VIOLET}" stroke-width="3"/>'
                 + (f'<circle class="pulse" cx="{lx}" cy="{d:.0f}" r="3.5" fill="{CYAN}"/>' if i == 0 else ""))
    b.insert(1, rail)
    # training footer
    y -= 30
    b.append(f'<line x1="{X0}" y1="{y - 28}" x2="{W - X0}" y2="{y - 28}" stroke="#fff" stroke-opacity=".07"/>'
             f'<text x="{X0}" y="{y + 6}" font-family="{MONO}" font-size="{m.eb - 1}" font-weight="700" letter-spacing="2.2" '
             f'fill="{DIM}">ALSO TRAINED</text>')
    svg, y = para(TRAINING, X0 + (190 if desk else 0), y + (6 if desk else 40), m.small, m.slh, W - 2 * X0, TEXT)
    b.append(svg)
    return panel(W, round(y + 40), "".join(b), "Experience", aurora=((0.9, 0.1), (0.05, 0.9)))


AW = {True: (22, 17), False: (25, 20)}   # award title / tag sizes for desktop, phone


def models(m):
    """Open-weight and foundation models used hands-on: what I do with them, the models, and a real benchmark."""
    W, X0, desk = m.W, m.X0, m is DESKTOP
    hd, hy = header(m, "04", "MODEL_ZOO", "Open-Weight & Foundation Models" if desk else "Foundation Models", "")
    b = [hd]
    # legend: green = open weights, violet = API
    lx, ly = (W - X0, m.top) if desk else (X0, hy + 40)
    for kind, label in ((("api", "API") , ("open", "open-weight")) if desk else (("open", "open-weight"), ("api", "API"))):
        w = mw(label, m.eb - 1) + 22
        if desk:
            lx -= w
        b.append(f'<circle cx="{lx + 6}" cy="{ly - 5}" r="6" fill="{KIND[kind]}"/>'
                 f'<text x="{lx + 18}" y="{ly}" font-family="{MONO}" font-size="{m.eb - 1}" fill="{TEXT}">{label}</text>')
        lx = lx - 18 if desk else lx + w + 18
    y = hy + (52 if desk else 96)

    # what I do with them
    b.append(f'<text x="{X0}" y="{y}" font-family="{MONO}" font-size="{m.eb - 1}" font-weight="700" letter-spacing="2.2" '
             f'fill="{CYAN}">HOW I WORK WITH THEM</text>')
    y += 22
    ch, fs = (40, 16) if desk else (46, 19)
    x = X0
    for t in MODEL_USE:
        w = tw(t, fs) + 34
        if x + w > W - X0:
            x, y = X0, y + ch + 10
        b.append(f'<rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="{ch}" rx="{ch / 2}" fill="{CYAN}" fill-opacity=".08" '
                 f'stroke="{CYAN}" stroke-opacity=".35"/><text x="{x + 17:.0f}" y="{y + ch / 2 + fs * 0.36:.0f}" '
                 f'font-family="{FONT}" font-size="{fs}" font-weight="600" fill="{INK}">{esc(t)}</text>')
        x += w + 10
    y += ch + 44

    # the models, grouped like the tech stack
    ph, isz, gap, ns, gs = (50, 26, 10, 17, 13.5) if desk else (56, 30, 10, 20, 16)
    sx = X0 + LABEL_COL if desk else X0
    for label, items in MODEL_GROUPS:
        if desk:
            b.append(f'<text x="{X0}" y="{y + ph / 2 + 6:.0f}" font-family="{MONO}" font-size="{m.eb}" font-weight="700" '
                     f'letter-spacing="2.2" fill="{TEXT}">{esc(label.upper())}</text>')
        else:
            b.append(f'<text x="{X0}" y="{y + 14}" font-family="{MONO}" font-size="{m.eb}" font-weight="700" '
                     f'letter-spacing="2.2" fill="{CYAN}">{esc(label.upper())}</text>')
            y += 34
        x = sx
        for logo, name, use, kind in items:
            lw = (isz + 10) if logo else 0
            w = 16 + lw + tw(name, ns, True) + 10 + mw(use, gs) + 16 + 12 + 16
            if x + w > W - X0:
                x, y = sx, y + ph + gap
            b.append(f'<rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="{ph}" rx="{ph / 2}" fill="{TILE}" fill-opacity=".85" '
                     f'stroke="{KIND[kind]}" stroke-opacity=".35"/>')
            if logo:
                b.append(icon(logo, x + 16, y + (ph - isz) / 2, isz))
            b.append(f'<text x="{x + 16 + lw:.0f}" y="{y + ph / 2 + ns * 0.36:.0f}" font-family="{FONT}" font-size="{ns}" '
                     f'font-weight="700" fill="{INK}">{esc(name)}<tspan dx="10" font-family="{MONO}" font-size="{gs}" '
                     f'font-weight="400" fill="{MUTED}">{esc(use)}</tspan></text>'
                     f'<circle cx="{x + w - 20:.0f}" cy="{y + ph / 2}" r="5" fill="{KIND[kind]}"/>')
            x += w + gap
        y += ph + (28 if desk else 40)
        b.append(f'<line x1="{X0}" y1="{y - 14}" x2="{W - X0}" y2="{y - 14}" stroke="#fff" stroke-opacity=".05"/>')
    y += 22

    # benchmark from Floodtir: real numbers comparing open-weight and API models
    title, note, rows = BENCH
    tsvg, y = para(f"**{title}**", X0, y, m.eb - 1, m.eb + 8, W - 2 * X0, CYAN)
    b.append(tsvg.replace(f'fill="{INK}" font-weight="700"', 'font-weight="700"').replace(
        f'font-family="{FONT}"', f'font-family="{MONO}" letter-spacing="1.6"'))
    y += 34 if desk else 30
    bh, mx = (22, 22.0) if desk else (20, 22.0)
    nx = X0
    bx = X0 + 430 if desk else X0
    bw = (W - X0 - 120) - bx
    for name, mae, kind, size in rows:
        c = KIND[kind]
        if not desk:
            b.append(f'<text x="{X0}" y="{y}" font-family="{FONT}" font-size="{m.small}" font-weight="600" fill="{INK}">'
                     f'{esc(name)}<tspan dx="10" font-family="{MONO}" font-size="{m.small - 4}" fill="{DIM}">{size}</tspan></text>')
            y += 14
            top = y
        else:
            top = y - bh + 5
            b.append(f'<text x="{nx}" y="{y}" font-family="{FONT}" font-size="{m.small}" font-weight="600" fill="{INK}">'
                     f'{esc(name)}<tspan dx="10" font-family="{MONO}" font-size="{m.small - 4}" fill="{DIM}">{size}</tspan></text>')
        w = bw * mae / mx
        b.append(f'<rect x="{bx}" y="{top:.0f}" width="{bw:.0f}" height="{bh}" rx="{bh / 2}" fill="#fff" fill-opacity=".05"/>'
                 f'<rect x="{bx}" y="{top:.0f}" width="{w:.0f}" height="{bh}" rx="{bh / 2}" fill="{c}" fill-opacity=".85"/>'
                 f'<text x="{bx + w + 12:.0f}" y="{top + bh / 2 + m.small * 0.36:.0f}" font-family="{FONT}" '
                 f'font-size="{m.small}" font-weight="700" fill="{c}">{mae:.2f}</text>')
        y = top + bh + (30 if desk else 40)
    nsvg, y = para(note, X0, y + 4, m.small - 1.5, m.slh, W - 2 * X0, MUTED)
    b.append(nsvg)
    return panel(W, round(y + 40), "".join(b), "Open-weight and foundation models", aurora=((0.1, 0.9), (0.9, 0.1)))


def award_item(x, y, w, tier, event, result, org, m, desk):
    """Event name as the headline, the result as a coloured tag, the organiser beside it (or under it).
    Returns (svg, bottom edge)."""
    c = TIER[tier]
    ts, ss = AW[desk]
    tsvg, ty = para(f"**{event}**", x + 20, y, ts, ts + 8, w - 20, INK)
    py, ph = ty + 14, ss + 14
    pw = tw(result, ss, True) + 26
    mid = py + ph / 2 + ss * 0.36
    out = (f'<rect x="{x + 20}" y="{py:.0f}" width="{pw:.0f}" height="{ph}" rx="{ph / 2}" fill="{c}" fill-opacity=".14" '
           f'stroke="{c}" stroke-opacity=".5"/><text x="{x + 33}" y="{mid:.0f}" font-family="{FONT}" font-size="{ss}" '
           f'font-weight="700" fill="{c}">{esc(result)}</text>')
    ox = x + 20 + pw + 14
    if ox + tw(org, ss) <= x + w:
        out += f'<text x="{ox:.0f}" y="{mid:.0f}" font-family="{FONT}" font-size="{ss}" fill="{MUTED}">{esc(org)}</text>'
        end = py + ph
    else:
        osvg, oy = para(org, x + 20, py + ph + ss + 10, ss, ss + 8, w - 20, MUTED)
        out += osvg
        end = oy + 6
    bar = (f'<rect x="{x}" y="{y - ts + 1}" width="3.5" height="{end - y + ts - 1:.0f}" rx="1.75" fill="{c}"/>'
           f'<rect x="{x - 3}" y="{y - ts + 1}" width="9.5" height="{end - y + ts - 1:.0f}" rx="4" fill="{c}" fill-opacity=".12"/>')
    return bar + tsvg + out, end


def group_label(x, y, text, m):
    return (f'<circle cx="{x + 4}" cy="{y - 5}" r="4" fill="{CYAN}"/>'
            f'<text x="{x + 16}" y="{y}" font-family="{MONO}" font-size="{m.eb - 1}" font-weight="700" letter-spacing="2.2" '
            f'fill="{CYAN}">{esc(text)}</text>')


def awards(m):
    W, X0, desk = m.W, m.X0, m is DESKTOP
    TW = W - 2 * X0
    hd, hy = header(m, "05", "TRACK_RECORD", "Awards & Competitions", "")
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
            y += AW[desk][0] + (26 if desk else 30)
            for tier, event, result, org in items:
                svg, end = award_item(x, y, w, tier, event, result, org, m, desk)
                b.append(svg)
                y = end + AW[desk][0] + (26 if desk else 30)
            y += 4
        return y

    if desk:
        cw = (TW - 56) / 2
        e1 = column(X0, cw, AWARDS[:1], y0)                       # hackathons
        e2 = column(X0 + cw + 56, cw, AWARDS[1:], y0)             # ML challenges + robotics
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
    ts, gs, ds, dl, ss, rr = (27, 14, 18.5, 27.5, 14.5, 42) if desk else (29, 16, 21, 30.5, 17, 46)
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
    """Each tool is a pill with its logo (when there is one) and its name, grouped in labelled rows."""
    W, X0, desk = m.W, m.X0, m is DESKTOP
    hd, hy = header(m, "07", "TECH_STACK", "What I Build With", "~/stack --verbose")
    b = [hd]
    ph, isz, gap, fs = (46, 24, 10, 16.5) if desk else (52, 28, 10, 19)
    sx = X0 + LABEL_COL if desk else X0
    right = W - X0
    y = hy + 46
    for label, items in STACK:
        if not desk:
            b.append(f'<text x="{X0}" y="{y + 14}" font-family="{MONO}" font-size="{m.eb}" font-weight="700" '
                     f'letter-spacing="2.2" fill="{CYAN}">{esc(label.upper())}</text>')
            y += 34
        x, top = sx, y
        for it in items:
            logo = not it.startswith("#")
            name = NAMES.get(it, it) if logo else it[1:]
            w = (14 + isz + 10 if logo else 18) + tw(name, fs) + 18
            if x + w > right:
                x, y = sx, y + ph + gap
            b.append(f'<rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="{ph}" rx="{ph / 2}" fill="{TILE}" fill-opacity=".85" '
                     f'stroke="#fff" stroke-opacity="{".12" if logo else ".18"}"/>')
            tx = x + 18
            if logo:
                b.append(icon(it, x + 14, y + (ph - isz) / 2, isz))
                tx = x + 14 + isz + 10
            b.append(f'<text x="{tx:.0f}" y="{y + ph / 2 + fs * 0.36:.0f}" font-family="{FONT}" font-size="{fs}" '
                     f'font-weight="{600 if logo else 400}" fill="{INK if logo else TEXT}">{esc(name)}</text>')
            x += w + gap
        if desk:
            b.append(f'<text x="{X0}" y="{top + ph / 2 + 6:.0f}" font-family="{MONO}" font-size="{m.eb}" '
                     f'font-weight="700" letter-spacing="2.2" fill="{TEXT}">{esc(label.upper())}</text>')
        y += ph + (30 if desk else 38)
        b.append(f'<line x1="{X0}" y1="{y - 15}" x2="{W - X0}" y2="{y - 15}" stroke="#fff" stroke-opacity=".05"/>')
    b.pop()  # no divider after the last row
    return panel(W, round(y + 14), "".join(b), "Tech stack", aurora=((0.9, 0.1), (0.1, 0.9)))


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
    plain = lambda t: re.sub(r"\*\*|\[\[|\]\]", "", t)
    about_alt = (f"{ABOUT_HEADING} {plain(ABOUT)} I work on: " + "; ".join(f"{t} – {d}" for t, d, _ in PILLARS)
                 + ". Right now: " + "; ".join(plain(n) for n in NOW))
    exp_alt = "Experience: " + "; ".join(f"{r}, {o} ({d}): " + " ".join(plain(x) for x in xs)
                                         for _, r, o, d, xs in EXPERIENCE) + f". Also trained: {TRAINING}"
    models_alt = ("Open-weight and foundation models I work with. How: " + ", ".join(MODEL_USE) + ". Models: "
                  + "; ".join(f"{n} ({u}, {'open-weight' if k == 'open' else 'API'})" for _, its in MODEL_GROUPS
                              for _, n, u, k in its)
                  + f". {BENCH[0].capitalize()}: " + ", ".join(f"{n} {v} cm" for n, v, _, _ in BENCH[2]) + f". {BENCH[1]}")
    awards_alt = "Awards and competitions: " + "; ".join(f"{e}: {r} ({o})" for _, items in AWARDS for _, e, r, o in items)
    proj_alt = "Featured projects: " + "; ".join(f"{p[1]} ({p[2]}): {p[3].rstrip('.')}" for p in PROJECTS)
    stack_alt = "Tech stack. " + "; ".join(f"{l}: " + ", ".join(NAMES.get(i, i.lstrip("#")) for i in its)
                                           for l, its in STACK)
    links = " &#183; ".join(f'<a href="https://github.com/{USER}/{r}"><b>{esc(t)}</b></a>'
                            for r, t in [(p[0], p[1]) for p in PROJECTS] + MORE_LINKS)
    contacts = "\n".join(f'  <a href="{href}"><img src="assets/contact-{f}.svg" height="52" alt="{esc(l)}: {esc(h)}" /></a>'
                         for f, _, l, h, href in CONTACTS)
    return (
        "<!-- Generated by scripts/build.py: edit the CONTENT section there, then run `python3 scripts/build.py`. -->\n"
        + pic("banner", f"{full}, {ROLE[0]}, {CHIP[1]} ({CHIP[2]}). Highlights: "
              + "; ".join(f"{a}: {b}" for a, b, _ in HIGHLIGHTS))
        + pic("wordmark", "whoami: NOCTENN, aka Natchapon, AI builder from Bangkok")
        + pic("about", about_alt)
        + pic("experience", exp_alt)
        + pic("projects", proj_alt)
        + f'<p align="center">{links}</p>\n\n'
        + pic("models", models_alt)
        + pic("awards", awards_alt)
        + pic("activity", "GitHub activity: contributions over the last year, repositories, stars and languages, refreshed every 6 hours",
              src=f"{RAW}/output/activity.svg", msrc=f"{RAW}/output/activity-m.svg")
        + pic("stack", stack_alt)
        + f'<p align="center">\n{contacts}\n</p>\n')


def main():
    cards = {"banner": banner, "wordmark": wordmark, "about": about, "experience": experience, "projects": projects,
             "models": models, "awards": awards, "stack": stack}
    for m, d in ((DESKTOP, "assets"), (MOBILE, "assets/m")):
        (REPO / d).mkdir(parents=True, exist_ok=True)
        for name, fn in cards.items():
            (REPO / d / f"{name}.svg").write_text(fn(m))
    for f, ic, label, handle, _ in CONTACTS:
        (REPO / "assets" / f"contact-{f}.svg").write_text(contact(ic, label, handle))
    (REPO / "README.md").write_text(readme())
    D = DESKTOP
    for label, _ in MODEL_GROUPS + STACK:
        assert mw(label.upper(), D.eb, 2.2) < LABEL_COL - 12, f"row label too long: {label}"
    pw = (D.W - 2 * D.X0 - 32) / 3
    for title, _, _ in PILLARS:
        assert tw(title, D.body + 1, True) < pw - 44, f"pillar title too long: {title}"
    for n, _, _, size in BENCH[2]:
        assert tw(n, D.small, True) + 10 + mw(size, D.small - 4) < 420, f"benchmark name too long: {n}"
    for p in sorted((REPO / "assets").rglob("*.svg")):
        assert p.read_text().count("<svg") >= 1 and "None" not in p.read_text(), p
        print(f"{p.relative_to(REPO)}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
