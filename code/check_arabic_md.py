"""Check Markdown files for the Arabic-on-GitHub problems described in docs/en/guide.md.

Usage:
  python check_arabic_md.py README.md docs            (files and folders; folders are searched for *.md)
  python check_arabic_md.py --no-info README.md
  python check_arabic_md.py --words README.md         (also advise on words: docs/glossary.md has another one)
  python check_arabic_md.py --github README.md        (in GitHub Actions: also marks each line; action.yml uses it)

Prints one line per finding:  path:line: LEVEL rule-id: message
  ERROR  breaks the rendering on github.com
  WARN   renders, but reads wrong or breaks in the phone app
  INFO   worth knowing (things the phone app does not draw)
  WORD   only with --words: the glossary chose another word. Advice, so it does not change the exit code
Exit code 1 when there is any ERROR or WARN, else 0.

The checks are line-based and simple; they do not parse Markdown fully. Fenced code blocks and inline code are skipped.
Lines between <!-- check-arabic: off --> and <!-- check-arabic: on --> are read (divs and code blocks still count)
but not reported: for examples that are wrong on purpose, such as a "before" next to an "after".
"""
import argparse
import html
import pathlib
import re
import sys

ARABIC = re.compile("[\\u0600-\\u06ff\\u0750-\\u077f\\u08a0-\\u08ff\\ufb50-\\ufdff\\ufe70-\\ufefe]")
ARABIC_LETTER = re.compile("[\\u0621-\\u064a\\u0671-\\u06d3\\u06fa-\\u06fc\\u0750-\\u077f\\u08a0-\\u08ff]")
LATIN_LETTER = re.compile("[A-Za-z\\u00c0-\\u024f]")
RLM_START = re.compile("^(&rlm;|\\u200f|&#x200f;|&#8207;)", re.I)
FENCE = re.compile(r"^\s*(?:>\s*)*(`{3,}|~{3,})")     # also under list items and inside > quotes
ALERT = re.compile(r"^\s*>\s*\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]", re.I)
# Block elements that can carry a direction or a centring over several lines.
_BLOCKS = r"(div|table|details|td|th|section|p|h[1-6]|blockquote|center)"
DIV_TAG = re.compile(r"<" + _BLOCKS + r"\b[^>]*>|</" + _BLOCKS + r"\s*>", re.I)
RTL_ATTR = re.compile(r"""dir\s*=\s*["']?rtl""", re.I)
LTR_ATTR = re.compile(r"""dir\s*=\s*["']?ltr""", re.I)
BLOCK_START = re.compile(r"^\s*<(?!/?(?:b|strong|a|code|kbd|sup|sub|ins|mark|del|s|span|br)\b)", re.I)
CENTER_ATTR = re.compile(r"""align\s*=\s*["']?center""", re.I)
PICTURE = re.compile(r"<picture\b|#gh-(dark|light)-mode-only", re.I)
ALIGN_RIGHT = re.compile(r"""align\s*=\s*["']?right""", re.I)
STRIPPED = re.compile(r"<(u|font|bdi|bdo|small)\b|<span\b[^>]*\bstyle\s*=", re.I)
ITALIC_TAG = re.compile(r"<(i|em)\b[^>]*>([^<]*)</\1>", re.I)
ITALIC_MD = re.compile(r"(?<![*\w])\*(?!\*|\s)([^*\n]+?)(?<!\s)\*(?!\*)|(?<![_\w])_(?!_|\s)([^_\n]+?)(?<!\s)_(?![_\w])")
BOLD_ITALIC = re.compile(r"(?<![*_\w])(\*{3}|_{3})(?![*_\s])([^*_\n]+?)(?<!\s)\1(?![*_\w])")   # ***bold and italic***
TASK = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+\[[ xX]\]\s")
QUOTE = re.compile(r"^\s*>")
LIST_ITEM = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+\S")
TABLE_ROW = re.compile(r"^\s*\|")
FOOTNOTE = re.compile(r"\[\^[^\]]+\]")
CODE_SPAN = re.compile(r"`([^`]+)`")
MATH_INLINE = re.compile(r"(?<!\\)\$[^$\n]+\$")
CODE_EDGE = re.compile(r"`([^`]+)`|<code>(.*?)</code>", re.I)
STRONG_EDGE = re.compile("[A-Za-z0-9\\u0621-\\u064a\\u0660-\\u0669]")
LRM_END = re.compile("(&lrm;|\\u200e)\\s*$", re.I)
LRI_END = re.compile("(&#x2066;|\\u2066)\\s*$", re.I)
LRM_START = re.compile("^\\s*(&lrm;|\\u200e)", re.I)
PDI_START = re.compile("^\\s*(&#x2069;|\\u2069)", re.I)
LATIN_ACROSS = re.compile("[\\u0621-\\u064a]\\s+[A-Za-z][\\w.]*(?:\\s+[A-Za-z][\\w.]*)*(?:\\s*[·—–]\\s*|\\s+/\\s+)[A-Za-z]")   # IEC/ISO, I/O: no spaces, one Latin run
# Number groups split by spaces or a spaced / long dash: 050 123 4567, 10:30 - 11:00. Hyphens with no spaces
# (050-123-4567, 2026-11-27) depend on the letter before them: reversed_numbers.
_NUM = r"\d+(?:[-./,:]\d+)*"
DIGIT_GROUPS = re.compile(r"(?<![\d.,:/-])" + _NUM + r"(?:(?:\s+[-–—]\s+|\s*[–—]\s*|\s+)" + _NUM + r")+")
# 2026-01-05, 050-123-4567, 2026-01. Not 1-5 or 2025-2026: a range reads right either way.
HYPHEN_NUMBER = re.compile(r"(?<![0-9A-Za-z_.:/-])(?:[0-9]+(?:-[0-9]+){2,}|[0-9]{4}-(?:0[1-9]|1[0-2]))(?![0-9-])")
LTR_ELEMENT = re.compile(r"""<(\w+)\b[^>]*\bdir\s*=\s*["']?ltr[^>]*>.*?</\1\s*>""", re.I)
IMAGE = re.compile(r"!\[[^\]]*\]\([^)]*\)|<img\b[^>]*>", re.I)
AUTO_DIR_TAG = re.compile(r"<(p|h[1-6])\b(?![^>]*\bdir\s*=)[^>]*>", re.I)       # GitHub adds dir="auto" to these
LONE_TAG = re.compile(r"^ {0,3}<[^<>]+>\s*$")          # a tag alone on its line opens an HTML block: no <p> around it
LINE_BREAK = re.compile(r"<br\b[^>]*>|(?: {2,}|\\)\n", re.I)
SHORTCODE = re.compile(r":[a-z0-9_+-]+:")                  # :rocket: is drawn as an emoji
ISOLATED = re.compile("(?:[\\u2066-\\u2068]|&#x206[678];).*?(?:\\u2069|&#x2069;)", re.I)
THEMATIC_BREAK = re.compile(r"^\s*([-*_])(\s*\1){2,}\s*$")
MUTE = re.compile(r"<!--\s*check-arabic:\s*(off|on)\s*-->", re.I)
# A line that starts with one of these tags opens an HTML block: Markdown is not read until the next blank line.
HTML_BLOCK = re.compile(r"^ {0,3}</?(?:div|p|center|details|summary|table|thead|tbody|tr|td|th|h[1-6]|section|blockquote"
                        r"|ul|ol|li|dl|dd|dt)(?=[\s>/]|$)", re.I)
QUOTE_MARKS = re.compile(r"^ {0,3}(?:>\s?)+")
RAW_MARKDOWN = re.compile(r"^\s*(?:#{1,6}\s|>\s|[-*+]\s|\d+[.)]\s|`{3}|~{3}|\|.*\|)"
                          r"|\*\*[^*\s][^*]*\*\*|\[[^\]]+\]\([^)\s]+\)|`[^`]+`")
CODE_ELEMENT = re.compile(r"<(code|pre)\b[^>]*>.*?(?:</\1>|$)", re.I)
IMG_TAG = re.compile(r"<img\b[^>]*>", re.I)
IMG_NO_ALT = re.compile(r"!\[\s*\]\(")
# Arabic letters in a shields.io address, typed or percent-encoded (%D8 to %DB start every Arabic letter).
SHIELDS_ARABIC = re.compile("img\\.shields\\.io/[^\\s\"')>]*(?:[\\u0600-\\u06ff]|%D[89AB]%)", re.I)
LEADING_MARKUP = re.compile(r"^\s*(?:#{1,6}\s+|>\s*|[-*+]\s+(?:\[[ xX]\]\s+)?|\d+[.)]\s+|\|\s*)")


def first_strong(text: str):
    """What decides the direction of a line under dir="auto": 'ar', 'latin', 'math' or None.

    Follows the browser rule: the first strong letter wins; digits, emoji and punctuation do not count. Inline code and
    link text count (their letters are in the paragraph); URLs, HTML tags and image alt text do not.
    """
    s = LEADING_MARKUP.sub("", text, count=1)
    s = ISOLATED.sub("", s)                              # isolated text does not decide the direction
    s = SHORTCODE.sub("", s)
    s = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", s)          # images: their alt text is not shown text
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)        # links: keep the link text
    s = re.sub(r"<[^>]+>", "", s)                        # HTML tags
    s = re.sub(r"&rlm;|&#x200f;|&#8207;", "\u200f", s, flags=re.I)   # the marks are strong letters
    s = re.sub(r"&lrm;|&#x200e;|&#8206;", "\u200e", s, flags=re.I)
    s = re.sub(r"&[a-z]+;|&#\w+;", "", s)                # other entities
    for i, ch in enumerate(s):
        if ch == "$" and s[i + 1:i + 2] != " " and MATH_INLINE.match(s, i):
            return "math"
        if ch == "\u200f":
            return "ar"
        if ch == "\u200e":
            return "latin"
        if ARABIC_LETTER.match(ch):
            return "ar"
        if LATIN_LETTER.match(ch):
            return "latin"
    return None


def is_arabic_line(text: str) -> bool:
    """More Arabic than Latin letters in the shown text (no code, URLs, tags, entities or pictures)."""
    shown = CODE_SPAN.sub("", text)
    shown = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", shown)
    shown = re.sub(r"\]\([^)]*\)", "]", shown)
    shown = re.sub(r"<[^>]*>|&#?\w+;", "", shown)
    return len(ARABIC_LETTER.findall(shown)) > len(LATIN_LETTER.findall(shown))


def list_flipped_by(lines: list[str], n: int) -> bool:
    """True when line n (1-based) starts a list whose first letter is Latin while a later item is Arabic."""
    first = lines[n - 1]
    if not re.match(r"^ {0,3}\S", first) or not LIST_ITEM.match(first) or is_arabic_line(first):
        return False                                     # an Arabic line that starts with Latin: rule starts-ltr
    above = next((x for x in reversed(lines[:n - 1]) if x.strip()), "")
    if LIST_ITEM.match(above) or (above[:1] == " " and lines[n - 2].strip()):
        return False                                     # not the first item
    items = [first]
    for x in lines[n:]:
        if not x.strip():
            break
        if LIST_ITEM.match(x):
            items.append(x)
    kind = next((k for k in map(first_strong, items) if k), None)
    return kind == "latin" and any(is_arabic_line(x) for x in items[1:])


def reversed_numbers(line: str, above: str = "") -> list[str]:
    """Hyphenated numbers (2026-01-05) that show their groups in reverse: those whose last letter before is Arabic.

    After an Arabic letter the browser treats digits as Arabic numbers, and a hyphen no longer joins them. A Latin letter,
    &lrm; or &rlm; in between, an isolate, or the start of the paragraph keeps the number whole. `above` is the line
    before, when this one goes on from it.
    """
    s = CODE_SPAN.sub(lambda m: re.sub(r"[&<>\[\]!|]", ".", m.group(1)), above + " " + line if above else line)
    s = LTR_ELEMENT.sub(" ", ISOLATED.sub(" ", s))
    s = re.sub(r"\]\([^)]*\)", "]", IMAGE.sub(" ", s))
    s = re.sub(r"<br\b[^>]*>|</?(?:p|td|th|li|h[1-6]|div)\b[^>]*>", "\n", s, flags=re.I)   # each starts afresh
    s = re.sub(r"<[^>]*>", "", s)
    s = re.sub(r"&rlm;|&#x200f;|&#8207;", "\u200f", s, flags=re.I)
    s = re.sub(r"&lrm;|&#x200e;|&#8206;", "\u200e", s, flags=re.I)
    s = re.sub(r"&#?\w+;", " ", s)
    if TABLE_ROW.match(line):
        s = s.replace("|", "\n")
    found = []
    for part in s.split("\n"):
        for m in HYPHEN_NUMBER.finditer(part):
            last = next((c for c in reversed(part[:m.start()])
                         if ARABIC_LETTER.match(c) or LATIN_LETTER.match(c) or c in "\u200e\u200f"), "")
            if last and ARABIC_LETTER.match(last):
                found.append(m.group(0))
    return found[len(reversed_numbers(above)):] if above else found


def is_picture_row(block: str) -> bool:
    """Two pictures or more on one line, in a paragraph with no letters: dir="auto" then means left to right."""
    return (first_strong(block.replace("\n", " ")) is None
            and any(len(IMAGE.findall(row)) > 1 for row in LINE_BREAK.split(block)))


def picture_row_at(lines: list[str], n: int, in_html: bool) -> bool:
    """True when a row of pictures without a direction starts on line n (1-based), which is inside the RTL div."""
    line = lines[n - 1]
    rest = []
    for x in lines[n - 1:]:
        if not x.strip():
            break
        rest.append(x)
    if in_html:                                          # <p align="center"><img> <img></p>
        for m in AUTO_DIR_TAG.finditer(CODE_SPAN.sub("", line)):
            block = "\n".join([CODE_SPAN.sub("", line)[m.end():]] + rest[1:])
            if is_picture_row(re.split(rf"</{m.group(1)}\s*>", block, maxsplit=1, flags=re.I)[0]):
                return True
        return False
    above = lines[n - 2] if n >= 2 else ""
    if above.strip() and not re.match(r"\s*#", above) and not above.rstrip().endswith("-->"):
        return False                                     # not the first line of the paragraph
    if LIST_ITEM.match(line):                            # one direction for the whole list
        items = re.split(r"\n(?=\s*(?:[-*+]|\d+[.)])\s)", CODE_SPAN.sub("", "\n".join(rest)))
        return (all(first_strong(LEADING_MARKUP.sub("", x, count=1)) is None for x in "\n".join(items).split("\n"))
                and any(map(is_picture_row, items)))
    if LONE_TAG.match(line) or TABLE_ROW.match(line) or QUOTE.match(line):
        return False
    if re.match(r"\s*#", line):
        rest = rest[:1]
    for k, x in enumerate(rest[1:], 1):
        if HTML_BLOCK.match(x) or LIST_ITEM.match(x) or QUOTE.match(x) or FENCE.match(x) or re.match(r"\s*#", x):
            rest = rest[:k]
            break
    return is_picture_row(CODE_SPAN.sub("", "\n".join(rest)))


def check_text(path: str, lines: list[str]):
    findings = []

    def add(n, level, rule, msg):
        findings.append((path, n, level, rule, msg))

    divs = []          # stack of open block elements: (name, "rtl" / "ltr" / "center" / "")
    fence_open = None  # the fence that opened the current code block
    fence_col = 0      # where that fence starts on its line
    alert = False      # inside a GitHub alert
    in_comment = False
    html_block = ""    # "html" / "quoted" inside an HTML block (up to the next blank line)
    in_pre = False     # inside <pre> in that block
    muted, mute = set(), False      # lines between check-arabic: off and on
    for n, raw in enumerate(lines, 1):
        line = raw.rstrip("\n")
        m = MUTE.search(line)
        if m:
            mute = m.group(1).lower() == "off"
        if mute:
            muted.add(n)
        direction = next((d for _, d in reversed(divs) if d in ("rtl", "ltr")), "")
        in_rtl = direction == "rtl"
        in_center = any(d == "center" for _, d in divs)

        fence = FENCE.match(line)
        if fence_open is not None:
            # A closing fence: same character, at least as long, nothing after it, not indented deeper than the
            # opening one plus three spaces (a deeper one is text inside the block).
            closes = (fence and fence.group(1)[0] == fence_open[0] and len(fence.group(1)) >= len(fence_open)
                      and not line[fence.end():].strip() and fence.start(1) <= fence_col + 3)
            if closes:
                fence_open = None
            continue

        # HTML blocks. </div> opens one too, so Markdown right under it is shown as raw text.
        inner = QUOTE_MARKS.sub("", line)
        if html_block == "quoted" and inner == line:
            html_block = ""
        block_line = inner if html_block == "quoted" else line
        if not block_line.strip():
            html_block, in_pre = "", False
        elif not in_comment and not line.lstrip().startswith("<!--"):
            if not html_block and HTML_BLOCK.match(inner):
                html_block = "html" if inner == line else "quoted"
                block_line = inner
            if html_block:
                raw_text = "" if in_pre else re.sub(r"<[^>]*>", "", CODE_ELEMENT.sub("", block_line))
                if "<pre" in block_line.lower():
                    in_pre = True
                if "</pre" in block_line.lower():
                    in_pre = False
                if RAW_MARKDOWN.search(raw_text) and (n - 1, "div-blank-line") not in {(f[1], f[3]) for f in findings}:
                    add(n, "ERROR", "markdown-in-html", "GitHub shows this Markdown as raw text: leave a blank line "
                        "between the HTML tag before it (</div> too) and the Markdown")

        # HTML comments are not shown. Text after "-->" on the same line still counts.
        if in_comment or line.lstrip().startswith("<!--"):
            end = line.find("-->")
            if end < 0:
                in_comment = True
                continue
            in_comment = False
            line = line[end + 3:]
            if not line.strip():
                continue
            fence = FENCE.match(line)

        # ```x``` at the start of a text line is inline code: a backtick fence has no backtick after it.
        if fence and fence.group(1)[0] == "`" and "`" in line[fence.end():]:
            fence = None

        if fence:
            fence_open = fence.group(1)
            fence_col = fence.start(1)
            html_block, in_pre = "", False
            lang = line[fence.end():].strip().split(" ")[0].lower()
            if lang in ("", "text", "txt", "plaintext"):
                # No highlighting: the block takes the direction around it.
                if in_rtl:
                    add(n, "WARN", "code-in-rtl-div", "a code block without a language inside <div dir=\"rtl\"> "
                        "shows right to left: close the div before it")
            else:
                # Highlighted: GitHub sets dir="auto", so the first letter in the block decides.
                letter = ""
                for x in lines[n:]:
                    if FENCE.match(x):
                        break
                    letter = next((c for c in x if ARABIC_LETTER.match(c) or LATIN_LETTER.match(c)), "")
                    if letter:
                        break
                if letter and ARABIC_LETTER.match(letter):
                    add(n, "WARN", "code-starts-arabic", "this code block's first letter is Arabic, so it shows "
                        "right to left: start it with a Latin line (an English comment), or outside the RTL div use ```text")
                elif in_rtl and lang != "mermaid":
                    add(n, "WARN", "code-in-rtl-div-phone", "the phone app has no dir=\"auto\", so this code block "
                        "shows right to left there: close the div before it")
            if "mermaid" in line.lower():
                add(n, "INFO", "mermaid-phone", "Mermaid is not drawn in the GitHub phone app")
            continue

        text = CODE_SPAN.sub("", line)  # the line without inline code
        has_ar = bool(ARABIC.search(line))

        # Block elements: every open and close on the line, in order (not those quoted in inline code). A close pops
        # back to the nearest open element of the same name, so an unclosed <td> ends with its </table>.
        for m in DIV_TAG.finditer(text):
            name = (m.group(1) or m.group(2)).lower()
            if m.group(0).startswith("</"):
                for k in range(len(divs) - 1, -1, -1):
                    if divs[k][0] == name:
                        del divs[k:]      # also what was left open inside it (<td>, <p>: no closing tag needed)
                        break
            else:
                tag = m.group(0)
                is_rtl = bool(RTL_ATTR.search(tag))
                divs.append((name, "rtl" if is_rtl else "ltr" if LTR_ATTR.search(tag)
                             else "center" if CENTER_ATTR.search(tag) or name == "center" else ""))
                if (is_rtl and name == "div" and line.strip() == tag and n < len(lines)
                        and lines[n].strip()
                        and not lines[n].lstrip().startswith("<")):
                    add(n, "ERROR", "div-blank-line",
                        "leave a blank line after <div dir=\"rtl\">, or the Markdown inside is not read")

        if ALERT.match(line):
            if in_rtl:
                add(n, "ERROR", "alert-in-rtl-div",
                    "GitHub alerts inside <div dir=\"rtl\"> are not drawn: close the div before the alert")
            alert = True
            continue
        if alert and not QUOTE.match(line):
            alert = False

        if STRIPPED.search(text):
            add(n, "WARN", "stripped-tag", "GitHub removes <u>, <font>, <bdi>, <bdo>, <small> and <span style>")
        if SHIELDS_ARABIC.search(text):
            add(n, "WARN", "shields-arabic", "shields.io pulls Arabic letters apart and reverses them: make the badge "
                "with code/arabic_cards.py badge")
        if in_rtl and (IMG_NO_ALT.search(text) or any(not re.search(r"\balt\s*=", t, re.I)
                                                      for t in IMG_TAG.findall(text))):
            add(n, "WARN", "picture-no-alt", "write the picture's text in alt: the phone app and screen readers show it "
                "when the picture does not load (alt=\"\" for a decoration)")
        if in_rtl and list_flipped_by(lines, n):
            add(n, "WARN", "list-starts-ltr", "a list takes its direction from its first item, and this one starts with "
                "a Latin word, so the Arabic items turn left to right too: start it with Arabic or &rlm;")
        if in_rtl and picture_row_at(lines, n, bool(html_block)):
            add(n, "WARN", "picture-row-ltr", "pictures on one line start from the left on the website, even in the RTL "
                "div: put them in <p dir=\"rtl\">...</p>, with no blank line inside it")
        if PICTURE.search(text):
            add(n, "WARN", "phone-picture", "the GitHub phone app does not load <picture> or #gh-*-mode-only "
                "pictures: use one plain <img> that reads on dark and light")
        for m in ALIGN_RIGHT.finditer(text):
            # Only on Arabic: on this line, or in the block this tag opens. A floated <img align="right"> is fine.
            opening = text[:m.start()].rfind("<")
            if text[opening:opening + 4].lower() == "<img":
                continue
            after = next((x for x in lines[n:] if x.strip()), "") if line.strip().endswith(">") else ""
            if has_ar or ARABIC.search(after):
                add(n, "WARN", "align-right", "align=\"right\" only moves Arabic to the right; the phone app keeps "
                    "it left to right and scrambles it: use dir=\"rtl\"")
                break

        # A line that goes on from the line above is part of the same paragraph: its first letter does not decide.
        prev = lines[n - 2] if n >= 2 else ""
        continues = (bool(prev.strip()) and not LIST_ITEM.match(line)
                     and not re.match(r"\s*(#|\||<|>|```|~~~)", prev) and not THEMATIC_BREAK.match(prev)
                     and not re.match(r"\s*(#|\||>|```|~~~)", line))
        for number in reversed_numbers(line, prev if continues else ""):
            add(n, "WARN", "hyphen-number-rtl", f"«{number}» after an Arabic word shows its groups in reverse order: "
                "put &#x2066; before it and &#x2069; after it")

        if not has_ar:
            continue

        # English lines that only quote an Arabic example are left alone by the direction checks.
        shown = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
        shown = re.sub(r"\]\([^)]*\)", "]", shown)
        shown = re.sub(r"<[^>]*>|&#?\w+;", "", shown)
        arabic_line = is_arabic_line(line)

        rtl_here = in_rtl or bool(RTL_ATTR.search(text))
        if rtl_here:
            # Code whose first or last character is a symbol (&rlm;, <div>, --flag): in right-to-left text that
            # symbol moves to the wrong side of the code. &lrm; on both sides keeps the code whole.
            for m in CODE_EDGE.finditer(line):
                # Backtick code shows its text as written; <code> content is HTML.
                body = m.group(1) if m.group(1) is not None else html.unescape(m.group(2))
                if not body.strip():
                    continue
                before, after = line[:m.start()], line[m.end():]
                if LRI_END.search(before) and PDI_START.match(after):
                    continue
                if ARABIC_LETTER.search(body) and LATIN_LETTER.search(body):
                    add(n, "WARN", "code-edge-rtl", f"code {m.group(0)!s:.40} mixes Arabic and Latin, so it is "
                        "scrambled in Arabic text: put &#x2066; before it and &#x2069; after it (a left-to-right "
                        "isolate)")
                elif STRONG_EDGE.match(body[0]) and STRONG_EDGE.match(body[-1]):
                    continue
                elif not (LRM_END.search(before) and LRM_START.match(after)):
                    add(n, "WARN", "code-edge-rtl", f"code {m.group(0)!s:.40} starts or ends with a symbol, which moves "
                        "to the wrong side in Arabic text: put &lrm; before and after it")
            # Digit groups split by spaces or a dash (050 123 4567, 10:30 - 11:00): in Arabic text the groups swap places.
            shown_text = CODE_SPAN.sub(lambda m: " " * len(m.group(0)), line)
            for m in DIGIT_GROUPS.finditer(shown_text):
                if arabic_line and not LRI_END.search(shown_text[:m.start()]):
                    add(n, "WARN", "digit-groups-rtl", f"«{m.group(0)}» in Arabic text shows its groups in reverse order: "
                        "put &#x2066; before it and &#x2069; after it")
            # A Latin word that ends the Arabic part joins the English after a separator (العربية على GitHub · Arabic):
            # GitHub then shows with the English. &rlm; after the Arabic part keeps it there.
            if LATIN_ACROSS.search(re.sub(r"\]\([^)]*\)", "]", text)):
                add(n, "WARN", "latin-across-separator", "a Latin word ending the Arabic part joins the English after "
                    "the separator: put &rlm; after the Arabic part")

        if alert and arabic_line and not rtl_here:
            add(n, "WARN", "alert-arabic-phone", "Arabic in a GitHub alert shows left to right in the phone "
                "app: write it as > <p dir=\"rtl\">...</p>")
        if (arabic_line and not alert and not in_rtl and not in_center and not TABLE_ROW.match(line)
                and not RTL_ATTR.search(text)):
            add(n, "WARN", "outside-rtl-div",
                "Arabic outside <div dir=\"rtl\">: the GitHub phone app shows it left to right")
        if ((in_center or CENTER_ATTR.search(text)) and not rtl_here and ARABIC_LETTER.search(shown)
                and LATIN_LETTER.search(shown)):
            add(n, "WARN", "center-mixed-phone", "a centered line that mixes Arabic and Latin has no direction in the "
                "phone app and comes out scrambled: give its element dir=\"rtl\" (<h4 dir=\"rtl\">)")
        if (arabic_line and LIST_ITEM.match(line) and n >= 3 and not lines[n - 2].strip()
                and LIST_ITEM.match(lines[n - 3])):
            add(n, "WARN", "loose-list", "blank line between Arabic list items: the list turns left to right "
                "(bullets on the left); remove the blank lines")
        if QUOTE.match(line) and arabic_line and not alert:
            add(n, "WARN", "quote", "quote bar stays on the left of Arabic text: avoid > quotes in Arabic")
        if TASK.match(line) and arabic_line:
            add(n, "WARN", "task-list", "task-list checkboxes cover Arabic words in the GitHub phone app")
        if FOOTNOTE.search(text) and arabic_line:
            add(n, "WARN", "footnote", "GitHub's footnote list is left to right: make Arabic footnotes by hand")
        if TABLE_ROW.match(line) and not in_rtl and arabic_line:
            add(n, "WARN", "table-outside-rtl-div",
                "Arabic table outside <div dir=\"rtl\">: its first column will be on the left")
        for m in ITALIC_TAG.finditer(text):
            if ARABIC.search(m.group(2)):
                add(n, "WARN", "italic", "Arabic has no italic; the browser only slants it")
        if not TABLE_ROW.match(line):
            body = LEADING_MARKUP.sub("", text, count=1)                          # not the "* " of a list item
            slanted = [m.group(1) or m.group(2) or "" for m in ITALIC_MD.finditer(body)]
            slanted += [m.group(2) for m in BOLD_ITALIC.finditer(body)]
            for part in slanted:
                if ARABIC.search(part):
                    add(n, "WARN", "italic", "Arabic has no italic; the browser only slants it")
        if arabic_line:
            for m in CODE_SPAN.finditer(line):
                if ARABIC.search(m.group(1)):
                    add(n, "INFO", "arabic-in-code", "Arabic in the code font looks thin and spaced out")
        if MATH_INLINE.search(text) or "$$" in text:
            add(n, "INFO", "math-phone", "math is not drawn in the GitHub phone app")

        stripped = LEADING_MARKUP.sub("", line, count=1)
        if re.match("^(&rlm;|\\u200f)\\$", stripped, re.I) and MATH_INLINE.match(stripped, stripped.index("$")):
            add(n, "ERROR", "rlm-math", "write &rlm; then a space before the math: &rlm;$ stops the math from rendering")
        elif (arabic_line and not continues and not RLM_START.match(stripped) and not TABLE_ROW.match(line)
              and not BLOCK_START.match(line) and not line.lstrip().startswith("$$")):
            kind = first_strong(line)
            if kind in ("latin", "math"):
                what = "a Latin word" if kind == "latin" else "math"
                fix = "&rlm;" if kind == "latin" else "&rlm; (with a space after it)"
                add(n, "WARN", "starts-ltr",
                    f"Arabic line starts with {what}, so it reads left to right: start it with {fix}")
    return [f for f in findings if f[1] not in muted]


MARKS = re.compile("[\\u064b-\\u0652\\u0670\\u0640]|&[rl]rm;|[\\u200e\\u200f]")    # vowel marks, tatweel, direction marks
AR = "\\u0621-\\u064a"
GLOSSARY = pathlib.Path(__file__).resolve().parent.parent / "docs" / "glossary.md"

# Other words that are also everyday Arabic (saving, a quality, a report...): a line can't tell which sense is meant.
ORDINARY = set("الحفظ التضمين الالتزام البلاغ المسألة القضية الصفة السمة".split())


def load_words(path) -> list:
    """(pattern, word, chosen word, English term) for the other words of the glossary's rows marked \u270e."""
    rows, chosen = [], set()
    for line in pathlib.Path(path).read_text(encoding="utf-8-sig").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not line.startswith("|") or len(cells) != 6:
            continue
        chosen.update(MARKS.sub("", w).strip() for w in cells[1].split("/"))
        if cells[5] == "\u270e":
            others = MARKS.sub("", re.sub(r"\([^)]*\)", "", re.sub(r"\]\([^)]*\)", "]", cells[3])))
            rows += [(w.strip(), cells[1], cells[0]) for w in others.split("\u060c") if ARABIC_LETTER.search(w)]
    out = []
    for word, use, term in rows:
        if word not in chosen and word not in ORDINARY:      # chosen: also the right word for another term
            core = re.escape(re.sub("^\\u0627\\u0644", "", word))
            out.append((re.compile(f"(?<![{AR}])[\\u0648\\u0641]?[\\u0628\\u0643]?(?:\\u0627\\u0644|\\u0644\\u0644|\\u0644)?{core}(?![{AR}])"),
                        word, use, term))
    return out


def check_words(path: str, lines: list[str], words: list):
    """Words the glossary replaced. Code, links' addresses and words between \u00ab\u00bb (words under discussion) are skipped."""
    findings, fence, mute = [], "", False
    for n, line in enumerate(lines, 1):
        m = MUTE.search(line)
        if m:
            mute = m.group(1).lower() == "off"
        f = FENCE.match(line)
        if f and (not fence or f.group(1).startswith(fence)):
            fence = "" if fence else f.group(1)
        elif not fence and not mute:
            text = re.sub(r"`[^`]*`|\]\([^)]*\)|<[^>]*>|\u00ab[^\u00bb]*\u00bb", " ", line)
            text = MARKS.sub("", text)
            findings += [(path, n, "WORD", "glossary-word", f"\u00ab{word}\u00bb: for {term} the glossary has \u00ab{use}\u00bb")
                         for rx, word, use, term in words if rx.search(text)]
    return findings


def files_from(args):
    for a in args:
        p = pathlib.Path(a)
        if p.is_dir():
            yield from sorted(x for x in p.rglob("*.md")
                              if not any(part.startswith(".") or part == "node_modules"
                                         for part in x.relative_to(p).parts[:-1]))
        else:
            yield p


def github_command(path: str, n: int, level: str, rule: str, msg: str) -> str:
    """A GitHub Actions command that shows the finding on its line in the pull request."""
    def esc(s, prop=False):
        s = s.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
        return s.replace(":", "%3A").replace(",", "%2C") if prop else s
    kind = {"ERROR": "error", "WARN": "warning"}.get(level, "notice")
    return f"::{kind} file={esc(path, True)},line={n},title={esc(rule, True)}::{esc(msg)}"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--no-info", action="store_true", help="hide INFO lines")
    ap.add_argument("--github", action="store_true", help="also print GitHub Actions commands that mark each line")
    ap.add_argument("--words", action="store_true", help="also advise on words the glossary replaced")
    ap.add_argument("--glossary", default=GLOSSARY, help="glossary for --words (default: this repo's docs/glossary.md)")
    args = ap.parse_args(argv)
    words = load_words(args.glossary) if args.words else []
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    bad = 0
    for f in files_from(args.paths):
        try:
            lines = f.read_text(encoding="utf-8-sig").splitlines()
        except (OSError, UnicodeDecodeError) as e:
            print(f"{f}: ERROR cannot read: {e}", file=sys.stderr)
            bad += 1
            continue
        for path, n, level, rule, msg in check_text(str(f), lines) + check_words(str(f), lines, words):
            if level == "INFO" and args.no_info:
                continue
            bad += level in ("ERROR", "WARN")
            print(f"{path}:{n}: {level} {rule}: {msg}")
            if args.github:
                print(github_command(f.as_posix(), n, level, rule, msg))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
