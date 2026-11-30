"""Draws the live GitHub activity card for the `output` branch.

Run:  python3 scripts/activity.py out     -> out/activity.svg (desktop) and out/activity-m.svg (phone)
Standard library only. The Activity workflow runs it every 6 hours; GITHUB_TOKEN is optional (higher rate limit).
"""
import gzip, http.client, json, os, re, sys, time, urllib.error, urllib.request
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from theme import (USER, FONT, MONO, INK, TEXT, MUTED, DIM, CYAN, VIOLET, EMERALD, AMBER, DESKTOP, MOBILE,
                   esc, panel, header, tile_stat)

ICT = timezone(timedelta(hours=7))
LEVELS = ["#131c31", "#0e4f63", "#0e7490", "#06b6d4", "#67e8f9"]   # GitHub's 5 contribution levels, cyan ramp
LANG = {"Python": "#3572A5", "TypeScript": "#3178c6", "JavaScript": "#f1e05a", "HTML": "#e34c26",
        "Jupyter Notebook": "#DA5B0B", "CSS": "#663399"}


def get(url, accept="application/vnd.github+json"):
    req = urllib.request.Request(url, headers={"User-Agent": "profile-activity-card", "Accept": accept,
                                               "Accept-Encoding": "gzip"})
    if os.environ.get("GITHUB_TOKEN") and "api.github.com" in url:
        req.add_header("Authorization", f"Bearer {os.environ['GITHUB_TOKEN']}")
    for attempt in range(3):                                   # GitHub occasionally drops a chunked response
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                data = r.read()
                return (gzip.decompress(data) if r.headers.get("Content-Encoding") == "gzip" else data).decode()
        except (http.client.IncompleteRead, urllib.error.URLError):
            if attempt == 2:
                raise
            time.sleep(2 * (attempt + 1))


def calendar():
    """Public contribution calendar -> ([(date, level)], total in the last year)."""
    page = get(f"https://github.com/users/{USER}/contributions", "text/html")
    cells = []
    for tag in re.findall(r"<td\b[^>]*ContributionCalendar-day[^>]*>", page):
        d, lv = re.search(r'data-date="([\d-]+)"', tag), re.search(r'data-level="(\d)"', tag)
        if d and lv:
            cells.append((date.fromisoformat(d.group(1)), int(lv.group(1))))
    total = re.search(r"([\d,]+)\s+contributions?\s+in the last year", page)
    # Fail loudly if GitHub changes its markup, instead of publishing an empty card.
    assert len(cells) >= 360 and total, f"could not parse the contribution calendar ({len(cells)} days)"
    return sorted(cells), int(total.group(1).replace(",", ""))


def stats():
    user = json.loads(get(f"https://api.github.com/users/{USER}"))
    repos = json.loads(get(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner&sort=pushed"))
    own = [r for r in repos if not r["fork"]]
    work = [r for r in own if r["name"] != USER]            # the profile repo itself is pushed by this job
    return dict(repos=user["public_repos"], followers=user["followers"],
                stars=sum(r["stargazers_count"] for r in own),
                langs=Counter(r["language"] for r in own if r["language"]).most_common(5),
                latest=(work[0]["name"], work[0]["pushed_at"]) if work else None)


def ago(iso, now):
    s = (now - datetime.fromisoformat(iso.replace("Z", "+00:00"))).total_seconds()
    for unit, n in (("day", 86400), ("hour", 3600), ("minute", 60)):
        if s >= n:
            k = int(s // n)
            return f"{k} {unit}{'s' if k > 1 else ''} ago"
    return "just now"


def card(m, cells, total, st, now):
    W, X0, desk = m.W, m.X0, m is DESKTOP
    TW = W - 2 * X0
    hd, hy = header(m, "06", "LIVE_SIGNAL", "GitHub Activity", f"updated {now:%d %b %Y · %H:%M} ICT")
    b = [hd]
    tiles = [("CONTRIBUTIONS", total, "in the last year", CYAN, total / 600),
             ("REPOSITORIES", st["repos"], "public", VIOLET, st["repos"] / 30),
             ("STARS", st["stars"], "across my repos", AMBER, st["stars"] / 50),
             ("FOLLOWERS", st["followers"], "on GitHub", EMERALD, st["followers"] / 50)]
    cols, gap, th = (4, 16, 134) if desk else (2, 16, 158)
    tw_ = (TW - gap * (cols - 1)) / cols
    ty = hy + 40
    for i, (label, value, sub, color, frac) in enumerate(tiles):
        b.append(tile_stat(round(X0 + (i % cols) * (tw_ + gap)), round(ty + (i // cols) * (th + gap)), round(tw_), th,
                           label, f"{value:,}", sub, color, frac, 34 if desk else 40))
    y = ty + (len(tiles) // cols) * (th + gap) + 40

    # contribution calendar: the full year on desktop, the last 26 weeks on phones
    if not desk:
        cells = [c for c in cells if c[0] > cells[-1][0] - timedelta(weeks=26)]
    d0 = cells[0][0]
    off = (d0.weekday() + 1) % 7                              # rows start on Sunday, like GitHub
    pitch, cs = 20, 16
    b.append(f'<text x="{X0}" y="{y}" font-family="{MONO}" font-size="{m.eb - 1}" font-weight="700" letter-spacing="2.2" '
             f'fill="{CYAN}">{"CONTRIBUTIONS · LAST 12 MONTHS" if desk else "LAST 6 MONTHS"}</text>')
    lx = W - X0 - 5 * (cs + 4) - mw_("more", m.eb - 2) - 8
    b.append(f'<text x="{lx - 8}" y="{y}" text-anchor="end" font-family="{MONO}" font-size="{m.eb - 2}" fill="{DIM}">less</text>')
    for i, c in enumerate(LEVELS):
        b.append(f'<rect x="{lx + i * (cs + 4)}" y="{y - cs + 3}" width="{cs}" height="{cs}" rx="4" fill="{c}"/>')
    b.append(f'<text x="{lx + 5 * (cs + 4) + 4}" y="{y}" font-family="{MONO}" font-size="{m.eb - 2}" fill="{DIM}">more</text>')
    gy, last_label = y + 44, -9
    for d, lv in cells:
        i = (d - d0).days + off
        col, row = divmod(i, 7)
        x = X0 + col * pitch
        if d.day == 1 and col - last_label >= 3:
            b.append(f'<text x="{x}" y="{gy - 10}" font-family="{MONO}" font-size="{m.eb - 3}" fill="{DIM}">{d:%b}</text>')
            last_label = col
        b.append(f'<rect x="{x}" y="{gy + row * pitch}" width="{cs}" height="{cs}" rx="4" fill="{LEVELS[lv]}"/>')
    y = gy + 7 * pitch + 46

    # languages by repository, then the latest push
    langs = st["langs"] or [("n/a", 1)]
    n = sum(k for _, k in langs)
    b.append(f'<text x="{X0}" y="{y}" font-family="{MONO}" font-size="{m.eb - 1}" font-weight="700" letter-spacing="2.2" '
             f'fill="{CYAN}">LANGUAGES BY REPO</text>')
    y += 20
    b.append(f'<clipPath id="lb"><rect x="{X0}" y="{y}" width="{TW}" height="10" rx="5"/></clipPath><g clip-path="url(#lb)">')
    x = X0
    for name, k in langs:
        w = TW * k / n
        b.append(f'<rect x="{x:.1f}" y="{y}" width="{w + 0.5:.1f}" height="10" fill="{LANG.get(name, MUTED)}"/>')
        x += w
    b.append("</g>")
    y += 40
    x = X0
    for name, k in langs:
        label = f"{name} {k}"
        w = 24 + len(label) * (m.small * 0.56) + 22
        if x + w > W - X0:
            x, y = X0, y + 32
        b.append(f'<circle cx="{x + 6}" cy="{y - 6}" r="6" fill="{LANG.get(name, MUTED)}"/>'
                 f'<text x="{x + 20}" y="{y}" font-family="{FONT}" font-size="{m.small}" fill="{TEXT}">{esc(name)} '
                 f'<tspan fill="{DIM}">{k}</tspan></text>')
        x += w
    if st["latest"]:
        name, iso = st["latest"]
        y += 44
        b.append(f'<text x="{X0}" y="{y}" font-family="{MONO}" font-size="{m.eb}" fill="{MUTED}">latest push '
                 f'<tspan fill="{EMERALD}">▸ {USER}/{esc(name)}</tspan> · {ago(iso, now)}</text>')
    return panel(W, y + 46, "".join(b), f"GitHub activity: {total} contributions in the last year")


def mw_(text, size):
    return len(text) * size * 0.61


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "out")
    out.mkdir(parents=True, exist_ok=True)
    cells, total = calendar()
    st, now = stats(), datetime.now(ICT)
    (out / "activity.svg").write_text(card(DESKTOP, cells, total, st, now))
    (out / "activity-m.svg").write_text(card(MOBILE, cells, total, st, now))
    print(f"{total} contributions, {st['repos']} repos, {st['stars']} stars -> {out}/")


if __name__ == "__main__":
    main()
