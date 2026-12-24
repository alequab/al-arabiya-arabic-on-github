"""Right-to-left README pictures: badge, quote card, GitHub stats card, alert head,
activity graph (the usual services draw these left to right).

    python code/arabic_cards.py badge --label "الترخيص" --value MIT --out docs/assets/badge-license.svg
    python code/arabic_cards.py quote --text "من جدّ وجد، ومن زرع حصد" --author "مثل عربي" --out quote.svg
    python code/arabic_cards.py stats --user YOUR-NAME --title "إحصاءات GitHub" --out stats.svg
    python code/arabic_cards.py alert --kind note --title "فائدة" --out docs/assets/alerts/note.svg
    python code/arabic_cards.py activity --user YOUR-NAME --out activity.svg

The label or title sits on the right, values on the left, as Arabic is read. The alert picture is the head of a
GitHub alert with an Arabic title, mirrored (bar and icon on the right): put the text under it as real text. The
activity graph runs from the right: the oldest day on the right, the number axis on the right. --font takes a Google
Fonts family (default Noto Sans Arabic): only the letters used are built into the picture. The stats card and the
activity graph read GitHub with the token in GITHUB_TOKEN or from `gh auth token`; they are still pictures, so make
them again (by hand or on a schedule in GitHub Actions) to refresh the numbers. --data file.json gives the numbers
instead (stats keys: stars, commits, prs, issues, contributed; activity: a list of [day label, count]).
"""
import argparse
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from xml.sax.saxutils import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from typing_svg import CONTROLS, attr, direction, font_face, save  # noqa: E402

AR = re.compile("[\u0600-\u06ff]")


def text_width(text, size):
    """Rough width: Arabic letters are narrower than Latin ones in most Arabic fonts."""
    w = 0.0
    for ch in CONTROLS.sub("", text):
        w += size * (0.48 if AR.match(ch) else 0.3 if ch == " " else 0.58)
    return w


def stack(font):
    return (f"'{font}', " if font else "") + "'Segoe UI', 'Noto Sans Arabic', Tahoma, sans-serif"


def svg_open(w, h, face, title):
    head = [f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {w:.0f} {h:.0f}' width='{w:.0f}' height='{h:.0f}' "
            f"role='img' aria-label='{attr(title)}'>", f"<title>{escape(title)}</title>"]
    if face:
        head.append(f"<style>{face}</style>")
    return head


def badge(label, value, color="#2ea44f", font=None, face="", size=11):
    """Label on the right (grey), value on the left (colour)."""
    pad = 7
    lw, vw = text_width(label, size) + 2 * pad, text_width(value, size) + 2 * pad
    w, h = lw + vw, 20
    out = svg_open(w, h, face, f"{label}: {value}")
    out += [f"<clipPath id='r'><rect width='{w:.0f}' height='{h}' rx='3'/></clipPath><g clip-path='url(#r)'>",
            f"<rect width='{vw:.1f}' height='{h}' fill='{escape(color)}'/>",
            f"<rect x='{vw:.1f}' width='{lw:.1f}' height='{h}' fill='#555'/></g>",
            f"<g font-family=\"{stack(font)}\" font-size='{size}' fill='#fff' text-anchor='middle' "
            f"dominant-baseline='central'>",
            f"<text x='{vw + lw / 2:.1f}' y='{h / 2}' direction='{direction(label)}'>{escape(label)}</text>",
            f"<text x='{vw / 2:.1f}' y='{h / 2}' direction='{direction(value)}'>{escape(value)}</text></g></svg>"]
    return "\n".join(out) + "\n"


def wrap(text, size, width):
    lines, line = [], ""
    for word in text.split():
        trial = (line + " " + word).strip()
        if line and text_width(trial, size) > width:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + [line] if line else lines


def quote(text, author, width=500, font=None, face="", size=20, color="#333", accent="#2f80ed", bg="#fffefe"):
    """Quote in «…» on the right, the author under it after a dash."""
    lines = wrap(f"«{text}»", size, width - 60)
    lh = size * 1.7
    h = 30 + lh * len(lines) + 40
    out = svg_open(width, h, face, f"{text} — {author}")
    out.append(f"<rect x='0.5' y='0.5' width='{width - 1}' height='{h - 1:.0f}' rx='6' fill='{escape(bg)}' "
               f"stroke='#e4e2e2'/>")
    out.append(f"<rect x='{width - 6}' y='14' width='3' height='{h - 28:.0f}' rx='1.5' fill='{escape(accent)}'/>")
    out.append(f"<g font-family=\"{stack(font)}\" direction='rtl' text-anchor='start'>")
    for i, line in enumerate(lines):
        out.append(f"<text x='{width - 24}' y='{30 + lh * i + size:.1f}' font-size='{size}' "
                   f"fill='{escape(color)}'>{escape(line)}</text>")
    out.append(f"<text x='{width - 24}' y='{30 + lh * len(lines) + 18:.1f}' font-size='{size * 0.7:.1f}' "
               f"fill='{escape(accent)}'>— {escape(author)}</text></g></svg>")
    return "\n".join(out) + "\n"


STATS_LABELS = [("stars", "مجموع النجوم"), ("commits", "الإيداعات (آخر 12 شهرًا)"), ("prs", "طلبات السحب"),
                ("issues", "المشكلات"), ("contributed", "مستودعات ساهم فيها مؤخرًا")]


def fmt_num(n):
    for size, unit in ((1_000_000, "M"), (1000, "k")):
        if n >= size * 0.99995:                         # 999950 is rounded up to 1M, not 1000k
            return f"{n / size:.1f}".replace(".0", "") + unit
    return str(n)


def stats(data, title, width=450, font=None, face="", title_color="#2f80ed", color="#434d58", bg="#fffefe"):
    """Title on the right; each row: label on the right, number on the left."""
    rows = [(label, fmt_num(int(data[key]))) for key, label in STATS_LABELS if key in data]
    h = 70 + 30 * len(rows)
    out = svg_open(width, h, face, title)
    out.append(f"<rect x='0.5' y='0.5' width='{width - 1}' height='{h - 1}' rx='4.5' fill='{escape(bg)}' "
               f"stroke='#e4e2e2'/>")
    out.append(f"<g font-family=\"{stack(font)}\">")
    out.append(f"<text x='{width - 25}' y='38' direction='rtl' font-size='18' font-weight='600' "
               f"fill='{escape(title_color)}'>{escape(title)}</text>")
    for i, (label, num) in enumerate(rows):
        y = 75 + 30 * i
        out.append(f"<circle cx='{width - 30}' cy='{y - 5}' r='4' fill='{escape(title_color)}'/>")
        out.append(f"<text x='{width - 45}' y='{y}' direction='rtl' font-size='14' fill='{escape(color)}'>"
                   f"{escape(label)}</text>")
        out.append(f"<text x='25' y='{y}' font-size='14' font-weight='700' fill='{escape(color)}'>{num}</text>")
    out.append("</g></svg>")
    return "\n".join(out) + "\n"


# GitHub's alert kinds: colour (one that reads on dark and light pages) and its Octicon (16px, MIT, primer/octicons).
ALERTS = {
    "note": ("#2f81f7", "M0 8a8 8 0 1 1 16 0A8 8 0 0 1 0 8Zm8-6.5a6.5 6.5 0 1 0 0 13 6.5 6.5 0 0 0 0-13ZM6.5 7.75A.75.75 "
             "0 0 1 7.25 7h1a.75.75 0 0 1 .75.75v2.75h.25a.75.75 0 0 1 0 1.5h-2a.75.75 0 0 1 0-1.5h.25v-2h-.25a.75.75 0 "
             "0 1-.75-.75ZM8 6a1 1 0 1 1 0-2 1 1 0 0 1 0 2Z"),
    "tip": ("#2da44e", "M8 1.5c-2.363 0-4 1.69-4 3.75 0 .984.424 1.625.984 2.304l.214.253c.223.264.47.556.673.848.284"
            ".411.537.896.621 1.49a.75.75 0 0 1-1.484.211c-.04-.282-.163-.547-.37-.847a8.456 8.456 0 0 0-.542-.68c-.08"
            "4-.1-.173-.205-.268-.32C3.201 7.75 2.5 6.766 2.5 5.25 2.5 2.31 4.863 0 8 0s5.5 2.31 5.5 5.25c0 1.516-.701 2"
            ".5-1.328 3.259-.095.115-.184.22-.268.319-.207.245-.383.453-.541.681-.208.3-.33.565-.37.847a.751.751 0 0 1"
            "-1.485-.212c.084-.593.337-1.078.621-1.489.203-.292.45-.584.673-.848.075-.088.147-.173.213-.253.561-.679.98"
            "5-1.32.985-2.304 0-2.06-1.637-3.75-4-3.75ZM5.75 12h4.5a.75.75 0 0 1 0 1.5h-4.5a.75.75 0 0 1 0-1.5ZM6 15.25"
            "a.75.75 0 0 1 .75-.75h2.5a.75.75 0 0 1 0 1.5h-2.5a.75.75 0 0 1-.75-.75Z"),
    "important": ("#8957e5", "M0 1.75C0 .784.784 0 1.75 0h12.5C15.216 0 16 .784 16 1.75v9.5A1.75 1.75 0 0 1 14.25 13"
                  "H8.06l-2.573 2.573A1.458 1.458 0 0 1 3 14.543V13H1.75A1.75 1.75 0 0 1 0 11.25Zm1.75-.25a.25.25 0 0 "
                  "0-.25.25v9.5c0 .138.112.25.25.25h2a.75.75 0 0 1 .75.75v2.19l2.72-2.72a.749.749 0 0 1 .53-.22h6.5a.2"
                  "5.25 0 0 0 .25-.25v-9.5a.25.25 0 0 0-.25-.25Zm7 2.25v2.5a.75.75 0 0 1-1.5 0v-2.5a.75.75 0 0 1 1.5 0"
                  "ZM9 9a1 1 0 1 1-2 0 1 1 0 0 1 2 0Z"),
    "warning": ("#bb8009", "M6.457 1.047c.659-1.234 2.427-1.234 3.086 0l6.082 11.378A1.75 1.75 0 0 1 14.082 15H1.918a"
                "1.75 1.75 0 0 1-1.543-2.575Zm1.763.707a.25.25 0 0 0-.44 0L1.698 13.132a.25.25 0 0 0 .22.368h12.164a.2"
                "5.25 0 0 0 .22-.368Zm.53 3.996v2.5a.75.75 0 0 1-1.5 0v-2.5a.75.75 0 0 1 1.5 0ZM9 11a1 1 0 1 1-2 0 1 1 "
                "0 0 1 2 0Z"),
    "caution": ("#e5534b", "M4.47.22A.749.749 0 0 1 5 0h6c.199 0 .389.079.53.22l4.25 4.25c.141.14.22.331.22.53v6a.749"
                ".749 0 0 1-.22.53l-4.25 4.25A.749.749 0 0 1 11 16H5a.749.749 0 0 1-.53-.22L.22 11.53A.749.749 0 0 1 0"
                " 11V5c0-.199.079-.389.22-.53Zm.84 1.28L1.5 5.31v5.38l3.81 3.81h5.38l3.81-3.81V5.31L10.69 1.5ZM8 4a.75"
                ".75 0 0 1 .75.75v3.5a.75.75 0 0 1-1.5 0v-3.5A.75.75 0 0 1 8 4Zm0 8a1 1 0 1 1 0-2 1 1 0 0 1 0 2Z"),
}


def alert(kind, title, width=760, font=None, face="", size=16):
    """Head of a GitHub-style alert, mirrored: colour bar on the right edge, then the icon, then the title to its left.
    No background, so it reads on dark and light pages. The alert's text goes under it as real text."""
    color, path = ALERTS[kind]
    h, bar, pad = 34, 4, 16
    ix = width - bar - pad - 16                 # icon, 16px
    out = svg_open(width, h, face, title)
    out.append(f"<rect x='{width - bar}' width='{bar}' height='{h}' rx='1' fill='{color}'/>")
    out.append(f"<path transform='translate({ix} {(h - 16) / 2:.0f})' fill='{color}' d='{path}'/>")
    out.append(f"<text x='{ix - 8}' y='{h / 2}' direction='rtl' text-anchor='start' dominant-baseline='central' "
               f"font-family=\"{stack(font)}\" font-size='{size}' font-weight='600' fill='{color}'>{escape(title)}</text>")
    out.append("</svg>")
    return "\n".join(out) + "\n"


def smooth(points):
    """SVG path through the points, smoothed (Catmull-Rom turned into cubic Béziers)."""
    d = f"M{points[0][0]:.1f} {points[0][1]:.1f}"
    for i in range(len(points) - 1):
        p0, p1, p2 = points[max(i - 1, 0)], points[i], points[i + 1]
        p3 = points[min(i + 2, len(points) - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}"
    return d


def activity(days, title, width=840, height=320, font=None, face="", line="#2f80ed", color="#434d58",
             bg="#fffefe", grid="#e4e2e2"):
    """Contributions per day as a line, read right to left: the oldest day on the right, the number axis on the
    right, the title on the right. days: list of (day-of-month label, count), oldest first."""
    if not days:
        raise ValueError("no days to draw")
    top, bottom, left, right = 62, 52, 24, 64          # plot margins; the number axis is on the right
    pw, ph = width - left - right, height - top - bottom
    peak = max([c for _, c in days] + [1])
    step = max(1, -(-peak // 8))                        # about 8 grid lines, whole numbers
    ymax = step * -(-peak // step)
    n = len(days)
    xs = [width - right - (pw * i / (n - 1) if n > 1 else 0) for i in range(n)]
    ys = [top + ph - ph * c / ymax for _, c in days]
    out = svg_open(width, height, face, title)
    out.append(f"<rect x='0.5' y='0.5' width='{width - 1}' height='{height - 1}' rx='4.5' fill='{escape(bg)}' "
               f"stroke='{escape(grid)}'/>")
    out.append(f"<g font-family=\"{stack(font)}\" fill='{escape(color)}'>")
    out.append(f"<text x='{width - 24}' y='36' direction='rtl' font-size='18' font-weight='600' "
               f"fill='{escape(line)}'>{escape(title)}</text>")
    for v in range(0, ymax + 1, step):                 # grid and numbers on the right
        y = top + ph - ph * v / ymax
        out.append(f"<line x1='{left}' x2='{width - right}' y1='{y:.1f}' y2='{y:.1f}' stroke='{escape(grid)}' "
                   f"stroke-dasharray='3 3'/>")
        out.append(f"<text x='{width - right + 8}' y='{y:.1f}' font-size='11' dominant-baseline='central'>{v}</text>")
    for (label, _), x in zip(days, xs):                 # day numbers under the plot, right to left
        out.append(f"<text x='{x:.1f}' y='{top + ph + 18}' font-size='11' text-anchor='middle'>{escape(label)}</text>")
    out.append(f"<text x='{left + pw / 2:.1f}' y='{height - 10}' direction='rtl' font-size='12' "
               f"text-anchor='middle'>الأيام</text>")
    cx, cy = width - 14, top + ph / 2
    out.append(f"<text x='{cx}' y='{cy:.1f}' direction='rtl' font-size='12' text-anchor='middle' "
               f"transform='rotate(90 {cx} {cy:.1f})'>المساهمات</text>")
    pts = list(zip(xs, ys))
    out.append(f"<path d='{smooth(pts)}' fill='none' stroke='{escape(line)}' stroke-width='2.5'/>")
    for x, y in pts:
        out.append(f"<circle cx='{x:.1f}' cy='{y:.1f}' r='3.5' fill='{escape(line)}'/>")
    out.append("</g></svg>")
    return "\n".join(out) + "\n"


ACTIVITY_QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
  weeks{contributionDays{date contributionCount}}}}}}"""


def github_activity(user, last=31):
    """The user's contributions on each of the last days, oldest first, as (day of month, count)."""
    cal = github_user(ACTIVITY_QUERY, user)["contributionsCollection"]["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]][-last:]
    return [(str(int(d["date"][8:])), d["contributionCount"]) for d in days]


# The 100 repositories with the most stars: GitHub gives no more at once, and the rest rarely have any.
QUERY = """query($login:String!){user(login:$login){
  repositories(ownerAffiliations:OWNER, isFork:false, first:100, orderBy:{field:STARGAZERS, direction:DESC}){
    nodes{stargazerCount}}
  contributionsCollection{totalCommitContributions}
  repositoriesContributedTo(first:1, contributionTypes:[COMMIT,ISSUE,PULL_REQUEST,REPOSITORY]){totalCount}
  pullRequests{totalCount} issues{totalCount}}}"""


def github_token():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        try:
            token = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True).stdout.strip()
        except OSError:                                 # gh is not installed
            pass
    if not token:
        raise ValueError("no token: set GITHUB_TOKEN or sign in with gh")
    return token


def github_user(query, user):
    """The user's part of GitHub's answer to a GraphQL query."""
    req = urllib.request.Request("https://api.github.com/graphql",
                                 data=json.dumps({"query": query, "variables": {"login": user}}).encode(),
                                 headers={"Authorization": "bearer " + github_token(),
                                          "Content-Type": "application/json"})
    try:
        answer = json.load(urllib.request.urlopen(req, timeout=30))
    except urllib.error.URLError as e:
        raise ValueError(f"cannot read the numbers from GitHub: {e}") from e
    found = (answer.get("data") or {}).get("user")
    if not found:
        raise ValueError("GitHub says: " + "; ".join(e["message"] for e in answer.get("errors", [])))
    return found


def github_stats(user):
    u = github_user(QUERY, user)
    return {"stars": sum(r["stargazerCount"] for r in u["repositories"]["nodes"]),
            "commits": u["contributionsCollection"]["totalCommitContributions"],
            "prs": u["pullRequests"]["totalCount"], "issues": u["issues"]["totalCount"],
            "contributed": u["repositoriesContributedTo"]["totalCount"]}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="kind", required=True)
    for name in ("badge", "quote", "stats", "alert", "activity"):
        s = sub.add_parser(name)
        s.add_argument("--font", default="Noto Sans Arabic", help="Google Fonts family, or '' for the reader's font")
        s.add_argument("--out", required=True)
    sub.choices["badge"].add_argument("--label", required=True)
    sub.choices["badge"].add_argument("--value", required=True)
    sub.choices["badge"].add_argument("--color", default="#2ea44f")
    sub.choices["quote"].add_argument("--text", required=True)
    sub.choices["quote"].add_argument("--author", required=True)
    sub.choices["alert"].add_argument("--kind", dest="kind_name", required=True, choices=sorted(ALERTS))
    sub.choices["alert"].add_argument("--title", required=True)
    sub.choices["alert"].add_argument("--width", type=int, default=760)
    sub.choices["activity"].add_argument("--user")
    sub.choices["activity"].add_argument("--data", help="JSON file: a list of [day label, count], oldest first")
    sub.choices["activity"].add_argument("--days", type=int, default=31)
    sub.choices["activity"].add_argument("--title", default="⁧نشاطي على GitHub⁩")
    sub.choices["stats"].add_argument("--user")
    sub.choices["stats"].add_argument("--data", help="JSON file with the numbers instead of reading GitHub")
    sub.choices["stats"].add_argument("--title", default="\u2067إحصاءات GitHub\u2069")
    a = p.parse_args(argv)
    try:
        save(a.out, draw(a, p))
    except (OSError, ValueError) as e:
        p.error(str(e))


def draw(a, p):
    if a.kind == "activity":
        if not (a.user or a.data):
            p.error("activity needs --user or --data")
        if a.data:
            with open(a.data, encoding="utf-8") as f:
                days = [(str(d), int(c)) for d, c in json.load(f)]
        else:
            days = github_activity(a.user, a.days)
        texts = a.title + "الأيام" + "المساهمات" + "0123456789"
    elif a.kind == "stats":
        if not (a.user or a.data):
            p.error("stats needs --user or --data")
        if a.data:
            with open(a.data, encoding="utf-8") as f:
                data = json.load(f)
        else:
            data = github_stats(a.user)
        texts = a.title + "".join(lbl for _, lbl in STATS_LABELS) + "0123456789.kM"
    elif a.kind == "badge":
        texts = a.label + a.value
    elif a.kind == "alert":
        texts = a.title
    else:
        texts = a.text + a.author + "«»—"
    weight = 600 if a.kind == "alert" else 400
    face = font_face(a.font, texts, weight) if a.font else ""
    if a.kind == "badge":
        return badge(a.label, a.value, a.color, a.font, face)
    if a.kind == "activity":
        return activity(days, a.title, font=a.font, face=face)
    if a.kind == "alert":
        return alert(a.kind_name, a.title, a.width, a.font, face)
    if a.kind == "quote":
        return quote(a.text, a.author, font=a.font, face=face)
    return stats(data, a.title, font=a.font, face=face)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
