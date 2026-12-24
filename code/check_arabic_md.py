"""Check Markdown files for the Arabic-on-GitHub problems described in docs/en/guide.md.

Usage:
  python check_arabic_md.py README.md docs            (files and folders; folders are searched for *.md)
  python check_arabic_md.py --no-info README.md
  python check_arabic_md.py --fix README.md          (repair what can be repaired, then show what is left)
  python check_arabic_md.py --words README.md         (also advise on words: docs/glossary.md has another one)
  python check_arabic_md.py --github README.md        (in GitHub Actions: also marks each line; action.yml uses it)

Prints one line per finding:  path:line: LEVEL rule-id: message
  ERROR  breaks the rendering on github.com
  WARN   renders, but reads wrong or breaks in the phone app
  INFO   worth knowing (things the phone app does not draw)
  WORD   only with --words: the glossary chose another word. Advice, so it does not change the exit code
The last line (on stderr) says how many files were checked and how many problems there are.
Exit code 1 when there is any ERROR or WARN, else 0.

The checks are line-based and simple; they do not parse Markdown fully. Fenced code blocks and inline code are skipped.
Lines between <!-- check-arabic: off --> and <!-- check-arabic: on --> are read (divs and code blocks still count)
but not reported: for examples that are wrong on purpose, such as a "before" next to an "after".
"""
import argparse
import glob
import html
import pathlib
import re
import sys
import unicodedata

ARABIC = re.compile("[\\u0600-\\u06ff\\u0750-\\u077f\\u08a0-\\u08ff\\ufb50-\\ufdff\\ufe70-\\ufefe]")
ARABIC_LETTER = re.compile("[\\u0621-\\u064a\\u0671-\\u06d3\\u06fa-\\u06fc\\u0750-\\u077f\\u08a0-\\u08ff]")
LATIN_LETTER = re.compile("[A-Za-z\\u00c0-\\u024f]")
RLM_START = re.compile("^(&rlm;|\\u200f|&#x200f;|&#8207;)", re.I)
FENCE = re.compile(r"^\s*(?:>\s*)*(`{3,}|~{3,})")     # also under list items and inside > quotes
ALERT = re.compile(r"^\s*>\s*\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]", re.I)
# Block elements that can carry a direction or a centring over several lines.
_BLOCKS = r"(div|table|details|td|th|section|p|h[1-6]|blockquote|center)"
DIV_TAG = re.compile(r"<" + _BLOCKS + r"\b[^>]*>|</" + _BLOCKS + r"\s*>", re.I)
TAG_START = re.compile(r"<[a-z][^<>]*$", re.I)            # a tag that does not end on its line
WHOLE_TAG = re.compile(r"""<[a-z](?:[^"'>]|"[^"]*"|'[^']*')*>""", re.I)
CLOSING_TAG = re.compile(r"^\s*</(div|details|section|td|th|blockquote|center)\s*>\s*$", re.I)
RTL_ATTR = re.compile(r"""dir\s*=\s*["']?rtl""", re.I)
LTR_ATTR = re.compile(r"""dir\s*=\s*["']?ltr""", re.I)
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
LATIN_ACROSS = re.compile("([\\u0621-\\u064a]\\s+[A-Za-z][\\w.]*(?:\\s+[A-Za-z][\\w.]*)*)((?:\\s*[·—–]\\s*|\\s+/\\s+)[A-Za-z])")   # IEC/ISO, I/O: no spaces, one Latin run
# Number groups split by spaces or a spaced / long dash: 050 123 4567, 10:30 - 11:00. Hyphens with no spaces
# (050-123-4567, 2026-11-27) depend on the letter before them: reversed_numbers.
_NUM = r"\d+(?:[-./,:]\d+)*"
DIGIT_GROUPS = re.compile(r"(?<![A-Za-z\d.,:/-])" + _NUM + r"(?:(?:\s+[-–—]\s+|\s*[–—]\s*|\s+)" + _NUM + r")+")
ARABIC_RANGE = re.compile("[\\u0660-\\u0669.,:/]+\\s*[-–—]\\s*[\\u0660-\\u0669.,:/]+")     # ٢٠١٩ - ٢٠٢٥ is read from the right
# 2026-01-05, 050-123-4567, 2026-01. Not 1-5 or 2025-2026: a range reads right either way.
HYPHEN_NUMBER = re.compile(r"(?<![0-9A-Za-z_.:/-])(?:[0-9]+(?:-[0-9]+){2,}|[0-9]{4}-(?:0[1-9]|1[0-2]))(?![0-9-])")
# A Latin term with a symbol at its edge. In right-to-left text the symbol moves to the other side: C++ shows as ++C.
TERM_END = re.compile(r"(?<![A-Za-z0-9_.-])(?:(?=[0-9_.-]*[A-Za-z])[A-Za-z0-9_.-]+(?:\+\+?|#)(?![\w+#])"
                      r"|[A-Za-z][A-Za-z0-9_.-]*\s+v?\d+(?:[./]\d+)*[+%](?![\w+]))")         # Python 3.10+, CPU 90%
TERM_START = re.compile(r"(?:(?:~|\.{1,2})?/\.?|\.|@|\$|#|--|-(?=[A-Za-z](?![\w-])))(?=[A-Za-z])[A-Za-z0-9_./@-]*")
PREFIX = re.compile("(?:^|[^\\u0600-\\u06ff])[\\u0648\\u0641\\u0628\\u0643\\u0644]{1,2}\\u0640?$")      # و ف ب ك ل join the next word
URL = re.compile(r"(?:https?://|www\.)[^\s)>\]]+", re.I)
ENTITY = re.compile(r"&#?\w+;")
MATH = re.compile(r"\$(?!\s)[^$\n]+(?<!\s)\$(?!\d)")
LTR_ELEMENT = re.compile(r"""<(\w+)\b[^>]*\bdir\s*=\s*["']?ltr[^>]*>.*?</\1\s*>""", re.I)
_ADDRESS = r"\((?:[^()]|\([^()]*\))*\)"                      # the address of a link; it may have brackets of its own
ADDRESS = re.compile(r"(?<=\])" + _ADDRESS)
IMAGE_MD = re.compile(r"!\[[^\]]*\]" + _ADDRESS)
IMAGE = re.compile(IMAGE_MD.pattern + r"|<img\b[^>]*>", re.I)
AUTO_DIR_TAG = re.compile(r"<(p|h[1-6])\b(?![^>]*\bdir\s*=)[^>]*>", re.I)       # GitHub adds dir="auto" to these
AUTO_DIR_ELEMENT = re.compile(r"<(p|h[1-6]|ul|ol)\b(?![^>]*\bdir\s*=)[^>]*>", re.I)      # and to HTML lists
FINAL_MARK = re.compile("[.!:\u060c\u2026][\\s*_~]*$")               # stays at the far right in a left-to-right line
LONE_TAG = re.compile(r"^ {0,3}<[^<>]+>\s*$")          # a tag alone on its line opens an HTML block: no <p> around it
LINE_BREAK = re.compile(r"<br\b[^>]*>|(?: {2,}|\\)\n", re.I)
SHORTCODE = re.compile(r":[a-z0-9_+-]+:")                  # :rocket: is drawn as an emoji
# Emoji made of letters, and flags, are left-to-right letters to the browser (T54): by their GitHub names.
LETTER_EMOJI = set("""new sos ok cool free up vs cl id ng a b ab o2 m parking information_source koko sa algeria bahrain comoros
    djibouti egypt iraq jordan kuwait lebanon libya mauritania morocco oman palestinian_territories qatar saudi_arabia somalia
    sudan syria tunisia united_arab_emirates yemen us uk gb fr de es it jp kr cn ru tr eu""".split())
ISOLATED = re.compile("(?:[\\u2066-\\u2068]|&#x206[678];).*?(?:\\u2069|&#x2069;)", re.I)
THEMATIC_BREAK = re.compile(r"^\s*([-*_])(\s*\1){2,}\s*$")
ITEM = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+(?=\S)")
NEW_BLOCK = re.compile(r"^\s*(?:#{1,6}\s|>|`{3}|~{3})")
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
WORD = re.compile("[^\\s|\\u060c\\u061b,;:()\\[\\]\u00ab\u00bb\"'\u00b7/\u2014\u2013]+")
# What languages written in Arabic letters call themselves: the names on a line of links to translations.
LANGUAGES = set("العربية عربي فارسی فارسي اردو کوردی كوردی پښتو سنڌي ئۇيغۇرچە".split())
LEADING_MARKUP = re.compile(r"^\s*(?:#{1,6}\s+|>\s*|[-*+]\s+(?:\[[ xX]\]\s+)?|\d+[.)]\s+|\|\s*)")


def first_strong(text: str):
    """What decides the direction of a line under dir="auto": 'ar', 'latin', 'math' or None.

    Follows the browser rule: the first strong letter wins; digits, most emoji and punctuation do not count. Flags and emoji
    made of letters do. Inline code and link text count too (their letters are in the paragraph); URLs, HTML tags and image
    alt text do not.
    """
    s = LEADING_MARKUP.sub("", text, count=1)
    s = ISOLATED.sub("", s)                              # isolated text does not decide the direction
    s = SHORTCODE.sub(lambda m: "A" if m.group(0)[1:-1] in LETTER_EMOJI else "", s)
    s = IMAGE_MD.sub("", s)                              # images: their alt text is not shown text
    s = ADDRESS.sub("", s)                               # links: keep the link text
    s = re.sub(r"<[^>]+>", "", s)                        # HTML tags
    s = re.sub(r"&rlm;|&#x200f;|&#8207;", "\u200f", s, flags=re.I)   # the marks are strong letters
    s = re.sub(r"&lrm;|&#x200e;|&#8206;", "\u200e", s, flags=re.I)
    s = re.sub(r"&[a-z]+;|&#\w+;", "", s)                # other entities
    for i, ch in enumerate(s):
        if ch == "$" and s[i + 1:i + 2] != " " and MATH_INLINE.match(s, i):
            return "math"
        kind = unicodedata.bidirectional(ch)               # the marks have one too
        if kind in ("AL", "R"):
            return "ar"
        if kind == "L":
            return "latin"
    return None


def shown_text(text: str) -> str:
    """The words a reader sees on this line: no code, URLs, tags, entities or pictures."""
    shown = CODE_SPAN.sub("", text)
    shown = ADDRESS.sub("", IMAGE_MD.sub("", shown))
    return re.sub(r"<[^>]*>|&#?\w+;", "", shown)


def names_languages(text: str) -> bool:
    """The only Arabic on the line is the name of a language, as in English · العربية: a line of links to translations."""
    words = [w.strip("*_") for w in WORD.findall(shown_text(text)) if ARABIC_LETTER.search(w)]
    return bool(words) and all(w in LANGUAGES for w in words) and not re.match(r"\s*(?:#|<h[1-6])", text, re.I)


def is_arabic_line(text: str, in_rtl=False) -> bool:
    """More Arabic than Latin in the shown text, in letters or in words: one long product name (PaddleOCR-VL-1.6) can have
    more letters than the Arabic words around it. in_rtl: in the RTL div two Arabic words are enough, the section is Arabic."""
    shown = shown_text(text)
    arabic, latin = len(ARABIC_LETTER.findall(shown)), len(LATIN_LETTER.findall(shown))
    if not arabic or names_languages(text):
        return False
    if arabic > latin or TABLE_ROW.match(text):                    # in a table the header row shows the language
        return arabic > latin
    words = WORD.findall(shown)
    arabic = sum(bool(ARABIC_LETTER.search(w)) for w in words)
    latin = sum(bool(LATIN_LETTER.search(w)) and not ARABIC_LETTER.search(w) for w in words)
    return arabic > latin or in_rtl and arabic > 1


def goes_on(line: str, prev: str) -> bool:
    """This line goes on from the line above, in the same paragraph."""
    if QUOTE.match(line) and QUOTE.match(prev) and not ALERT.match(prev):
        line, prev = QUOTE_MARKS.sub("", line), QUOTE_MARKS.sub("", prev)
        if not line.strip():
            return False
    return (bool(prev.strip()) and not LIST_ITEM.match(line) and not THEMATIC_BREAK.match(prev)
            and not re.match(r"\s*(#|\||<|>|```|~~~)", prev) and not re.match(r"\s*(#|\||>|```|~~~)", line))


def arabic_lines(lines: list[str]) -> set:
    """The lines of Arabic text. The lines of one paragraph are judged together: a line of Arabic examples in a wrapped
    English paragraph is not Arabic text."""
    found, paragraph = set(), []

    def end():
        if paragraph and is_arabic_line(" ".join(at.text for at in paragraph), paragraph[0].direction == "rtl"):
            found.update(at.n for at in paragraph)
        paragraph.clear()

    for at in walk(lines):
        if at.kind != "text":
            end()
            continue
        if not (paragraph and goes_on(at.text, paragraph[-1].text)):
            end()
        paragraph.append(at)
    end()
    return found


def no_code_or_tags(line: str) -> str:
    """The line with code, tags and link addresses blanked out: same length, so positions stay true."""
    return re.sub(r"`[^`]+`|<[^>]*>|" + ADDRESS.pattern, lambda m: " " * len(m.group(0)), line)


def loose_codes(line: str):
    """Inline code that loses its order in right-to-left text, as (match, mixed). mixed: Arabic and Latin letters in one
    code. Else its first or last character is a symbol (&rlm;, <div>, --flag), which moves to the wrong side of it."""
    for m in CODE_EDGE.finditer(line):
        # Backtick code shows its text as written; <code> content is HTML.
        body = m.group(1) if m.group(1) is not None else html.unescape(m.group(2))
        before, after = line[:m.start()], line[m.end():]
        if not body.strip() or (LRI_END.search(before) and PDI_START.match(after)):
            continue
        if ARABIC_LETTER.search(body) and LATIN_LETTER.search(body):
            yield m, True
        elif not (STRONG_EDGE.match(body[0]) and STRONG_EDGE.match(body[-1])
                  or LRM_END.search(before) and LRM_START.match(after)):
            yield m, False


def elements_starting_ltr(lines: list[str], n: int) -> list:
    """The start tags on line n of <p>, headings and lists with no dir whose Arabic text starts with a Latin word."""
    line, found = CODE_SPAN.sub(lambda m: " " * len(m.group(0)), lines[n - 1]), []
    for m in AUTO_DIR_ELEMENT.finditer(line):
        end, text = re.compile(rf"</{m.group(1)}\s*>", re.I), line[m.end():]
        for x in lines[n:n + 100]:
            if end.search(text) or not (x.strip() or m.group(1).lower() in ("ul", "ol")):
                break                                      # a blank line ends <p> and what is read in a heading
            text += "\n" + x
        text = end.split(text, maxsplit=1)[0]
        if first_strong(text) == "latin" and is_arabic_line(text):
            found.append(m)
    return found


class List:
    """One Markdown list, without its inner lists."""
    __slots__ = ("items", "loose", "holder")

    def __init__(self, holder=None):
        self.holder = holder                                # (list, line number) of the item it stands in
        self.items = {}                                     # the text of each item, by its line number
        self.loose = []                                     # lines under a blank line that make the list loose

    def decided_by(self) -> int:
        """The item that decides the direction of the whole list: the first one with a letter. GitHub puts dir="auto" on the
        list, not on its items (T49)."""
        return next((n for n, text in self.items.items() if first_strong(text)), 0)


def lists(lines: list[str]) -> list:
    """The lists of a file, inner ones too. A list is loose when a blank line stands between two items or inside one: GitHub
    then puts every item in its own <p dir="auto">, and the list itself falls back to left to right (T34, T53)."""
    found, stack, blank = [], [], False       # stack: the open items, as (where the text starts, mark, list, line number)
    for at in walk(lines):
        text = at.text.expandtabs(4)
        if at.kind in ("code", "comment"):
            blank = False
            continue
        if not text.strip():
            blank = True
            continue
        lead, last = len(text) - len(text.lstrip()), None
        item = None if at.kind == "fence" or THEMATIC_BREAK.match(text) else ITEM.match(text)
        if stack and not (blank or item or at.kind == "fence" or NEW_BLOCK.match(text) or HTML_BLOCK.match(text)):
            stack[-1][2].items[stack[-1][3]] += "\n" + text       # the same paragraph goes on, even with less indent
            continue
        while stack and lead < stack[-1][0]:
            last = stack.pop()
        around = stack[-1][2] if stack else None
        if item and (stack or lead < 4):
            mark = item.group(0).strip()[-1]
            if last and last[1] == mark:
                here = last[2]
                if blank:
                    here.loose.append(at.n)
            else:
                here = List(stack[-1][2:] if stack else None)
                found.append(here)
                if blank and around:
                    around.loose.append(at.n)
            here.items[at.n] = text
            stack.append((item.end(), mark, here, at.n))
        elif around and blank:
            around.loose.append(at.n)
        blank = False
    return found


def strong_text(line: str) -> str:
    """The line as the browser's direction rules see it, at the same length: what counts as a letter stays (code too), tags,
    addresses, pictures and isolated text are blank, marks are the real characters, and each cell or element starts a line."""
    def fill(first=""):
        return lambda m: first + " " * (len(m.group(0)) - len(first))

    s = CODE_SPAN.sub(lambda m: re.sub(r"[&<>\[\]!|()]", ".", m.group(0)), line)
    s = LTR_ELEMENT.sub(fill(), s)
    s = IMAGE.sub(fill(), s)
    s = ADDRESS.sub(fill(), s)
    s = re.sub(r"<br\b[^>]*>|</?(?:p|td|th|li|h[1-6]|div)\b[^>]*>", fill("\n"), s, flags=re.I)
    s = re.sub(r"<[^>]*>", fill(), s)
    s = re.sub(r"&rlm;|&#x200f;|&#8207;", fill("\u200f"), s, flags=re.I)
    s = re.sub(r"&lrm;|&#x200e;|&#8206;", fill("\u200e"), s, flags=re.I)
    s = ISOLATED.sub(fill(), s)
    s = re.sub(r"&#?\w+;", fill(), s)
    return s.replace("|", "\n") if TABLE_ROW.match(line) else s


def strong_letter(text) -> str:
    """The first letter or direction mark in these characters, or "" when a line ends first."""
    c = next((c for c in text if c == "\n" or unicodedata.bidirectional(c) in ("L", "R", "AL")), "")
    return c.strip()


def is_ltr(letter: str) -> bool:
    return bool(letter) and unicodedata.bidirectional(letter) == "L"


def stays(strong: str, at: int, forward: bool) -> bool:
    """The symbol at this place stays beside its Latin term: more left-to-right text comes next to it. Brackets with Arabic
    inside count as Arabic: C++ (لغة)."""
    side = strong[at:] if forward else strong[:at][::-1]
    opening, closing = "()" if forward else ")("
    bracket = re.match(rf"[^\w\n\u200e\u200f{re.escape(opening)}]*{re.escape(opening)}([^\n{re.escape(closing)}]*)", side)
    if bracket and ARABIC_LETTER.search(bracket.group(1)):
        return False
    return is_ltr(strong_letter(side))


def reversed_numbers(line: str, above: str = "") -> list[str]:
    """Hyphenated numbers (2026-01-05) that show their groups in reverse: those whose last letter before is Arabic.

    After an Arabic letter the browser treats digits as Arabic numbers, and a hyphen no longer joins them. A Latin letter,
    &lrm; or &rlm; in between, an isolate, or the start of the paragraph keeps the number whole. `above` is the line
    before, when this one goes on from it.
    """
    s, start = strong_text(line), 0
    if above:
        s = strong_text(above) + " " + s
        start = len(s) - len(line)
    return [m.group(0) for m in HYPHEN_NUMBER.finditer(s, start)
            if unicodedata.bidirectional(strong_letter(reversed(s[:m.start()])) or " ") == "AL"]


def loose_terms(line: str) -> list[tuple]:
    """Latin terms with a symbol at their edge that shows on the wrong side in right-to-left text (C++ as ++C, .NET as
    NET.), as (term, where &lrm; belongs, "after" / "before"). The symbol stays in place next to more Latin text."""
    seen, strong, found = no_code_or_tags(line), strong_text(line), []
    for other in (URL, ENTITY, MATH):
        seen = other.sub(lambda m: " " * len(m.group(0)), seen)
    for m in TERM_END.finditer(seen):
        if strong[m.start():m.end()].strip() and not stays(strong, m.end(), True):               # blank: in an isolate
            found.append((m.group(0), m.end(), "after"))
    for m in TERM_START.finditer(seen):
        before = line[:m.start()]
        if m.group(0)[0] == "#" and not before.strip():
            continue                                           # a heading with no space after the #
        # الواجهة/API: the slash parts two words. كلمة.GitHub: a full stop with no space after it.
        alone = not before or before[-1] in " \u00a0([{«\"'،؛:|>" or before.endswith("**") or PREFIX.search(before)
        if alone and strong[m.start():m.end()].strip() and not stays(strong, m.start(), False):
            found.append((m.group(0).rstrip(".-"), m.start(), "before"))
    return found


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
    if (above.strip() and not re.match(r"\s*#", above) and not above.rstrip().endswith("-->")
            and not THEMATIC_BREAK.match(above)):
        return False                                     # not the first line of the paragraph
    if LIST_ITEM.match(line):                            # one direction for the whole list
        items = re.split(r"\n(?=\s*(?:[-*+]|\d+[.)])\s)", CODE_SPAN.sub("", "\n".join(rest)))
        return (all(first_strong(LEADING_MARKUP.sub("", x, count=1)) is None for x in "\n".join(items).split("\n"))
                and any(map(is_picture_row, items)))
    if LONE_TAG.match(line) or TABLE_ROW.match(line) or QUOTE.match(line) or THEMATIC_BREAK.match(line):
        return False
    if re.match(r"\s*#", line):
        rest = rest[:1]
    for k, x in enumerate(rest[1:], 1):
        if HTML_BLOCK.match(x) or LIST_ITEM.match(x) or QUOTE.match(x) or FENCE.match(x) or re.match(r"\s*#", x):
            rest = rest[:k]
            break
    return is_picture_row(CODE_SPAN.sub("", "\n".join(rest)))


def tag_over_lines(lines: list[str], n: int):
    """The tag that starts on line n and ends on a later line of the same paragraph, as (where it starts on its line, the
    whole tag, its last line, where it ends there), or None."""
    line = CODE_SPAN.sub(lambda m: " " * len(m.group(0)), lines[n - 1])
    at = TAG_START.search(line)
    if not at:
        return None
    tag = line[at.start():]
    for k in range(n, len(lines)):
        if not lines[k].strip():
            return None
        before = len(tag) + 1
        tag += "\n" + lines[k]
        whole = WHOLE_TAG.match(tag)
        if whole:
            return at.start(), whole.group(0).replace("\n", " "), k + 1, whole.end() - before
    return None


class Line:
    """One line of a file, as walk() sees it."""
    __slots__ = ("n", "text", "kind", "open", "muted")

    def __init__(self, n, text, kind, tags, muted):
        self.n, self.text, self.kind, self.muted = n, text, kind, muted     # n: line number from 1
        self.open = tags                                   # block elements open before this line: (name, what, line)

    @property
    def direction(self):
        """What the nearest dir="..." around the line says: "rtl", "ltr" or ""."""
        return next((d for _, d, _ in reversed(self.open) if d in ("rtl", "ltr")), "")

    @property
    def center(self):
        return any(d == "center" for _, d, _ in self.open)


def walk(lines: list[str]):
    """Yield a Line for each line. kind: "fence" (opens a code block), "code" (inside it, and its closing fence),
    "comment" (nothing of it is shown) or "text": the line without a comment, or a tag over several lines, that starts or
    ends on it. muted: between check-arabic: off and on."""
    tags = []          # stack of open block elements: (name, "rtl" / "ltr" / "center" / "", line number)
    fence_open = None  # the fence that opened the current code block
    fence_col = 0      # where that fence starts on its line
    in_comment = mute = False
    long_tag = None    # the tag over several lines that this line is in: (its start, the tag, last line, its end there)

    def follow(text, n):
        """Block elements: every open and close, in order. A close pops back to the nearest open element of the same
        name, so an unclosed <td> ends with its </table>."""
        for m in DIV_TAG.finditer(text):
            name = (m.group(1) or m.group(2)).lower()
            if m.group(0).startswith("</"):
                for k in range(len(tags) - 1, -1, -1):
                    if tags[k][0] == name:
                        del tags[k:]      # also what was left open inside it (<td>, <p>: no closing tag needed)
                        break
            else:
                tag = m.group(0)
                if tags and tags[-1][0] == "p":
                    tags.pop()
                tags.append((name, "rtl" if RTL_ATTR.search(tag) else "ltr" if LTR_ATTR.search(tag)
                             else "center" if CENTER_ATTR.search(tag) or name == "center" else "", n))

    for n, raw in enumerate(lines, 1):
        line = raw.rstrip("\n")
        m = MUTE.search(line)
        if m:
            mute = m.group(1).lower() == "off"
        fence = FENCE.match(line)
        if fence_open is not None:
            # A closing fence: same character, at least as long, nothing after it, not indented deeper than the
            # opening one plus three spaces (a deeper one is text inside the block).
            closes = (fence and fence.group(1)[0] == fence_open[0] and len(fence.group(1)) >= len(fence_open)
                      and not line[fence.end():].strip() and fence.start(1) <= fence_col + 3)
            yield Line(n, line, "code", tuple(tags), mute)
            if closes:
                fence_open = None
            continue

        # HTML comments are not shown. Text after "-->" on the same line still counts.
        if in_comment or line.lstrip().startswith("<!--"):
            end = line.find("-->")
            in_comment = end < 0
            line = "" if in_comment else line[end + 3:]
            if not line.strip():
                yield Line(n, raw, "comment", tuple(tags), mute)
                continue
            fence = FENCE.match(line)

        # ```x``` at the start of a text line is inline code: a backtick fence has no backtick after it.
        if fence and not (fence.group(1)[0] == "`" and "`" in line[fence.end():]):
            fence_open, fence_col = fence.group(1), fence.start(1)
            yield Line(n, line, "fence", tuple(tags), mute)
            continue

        if long_tag:
            line = line[long_tag[3]:] if n == long_tag[2] else ""
            long_tag = None if n == long_tag[2] else long_tag
        if not long_tag and (over := tag_over_lines([*lines[:n - 1], line, *lines[n:]], n) if "<" in line else None):
            long_tag, line = over, line[:over[0]]
            follow(over[1], n)
        if line != raw.rstrip("\n") and not line.strip():
            yield Line(n, raw, "comment", tuple(tags), mute)
            continue

        # The browser ends an open <p> at the next block, so a blank line ends it (T51 I): <p dir="rtl"> does not reach
        # Markdown under a blank line.
        while not line.strip() and tags and tags[-1][0] == "p":
            tags.pop()
        yield Line(n, line, "text", tuple(tags), mute)
        follow(CODE_SPAN.sub("", line), n)                     # not the tags quoted in inline code


def runs(lines: list[str], marked: set) -> list[tuple]:
    """(first line, last line, fits) of each stretch with marked lines. Blank lines, pictures, rules and the English items of
    an Arabic list may lie inside it. A code block, an alert, an English paragraph, muted lines and a tag that opens or
    closes an element around other lines end it. fits: one RTL div can hold it. False for text indented under a list item
    that a code block has cut off."""
    found, run, block = [], None, []
    first_item, offset = 0, 0           # the list so far: its first line (0: cut off by code), and where its text starts

    def end_block(after):
        """Look at the block of lines that just ended; after: the elements open now."""
        nonlocal run, first_item, offset
        if not block:
            return
        first, last, text = block[0], block[-1], block[0].text.expandtabs(4)
        item, nested = LIST_ITEM.match(text), offset and len(text) - len(text.lstrip()) >= offset
        if not nested:
            if not item:
                first_item = offset = 0
            else:
                first_item = first_item or first.n
                offset = len(re.match(r"\s*(?:[-*+]|\d+[.)])\s+", text).group(0))
        if first.open != after or ALERT.match(text) or any(at.muted for at in block):
            run, first_item, offset = None, 0, 0
        elif any(at.n in marked for at in block):
            if run and run[3] == first.open:
                run[1] = last.n
            else:
                run = [first_item or first.n, last.n, not nested or first_item > 0, first.open]
                found.append(run)
        elif any(LATIN_LETTER.search(shown_text(at.text)) for at in block) and not (run and (item or nested)):
            run = None
        block.clear()

    at = None
    for at in walk([*lines, ""]):
        if at.kind == "text" and at.text.strip():
            closing = CLOSING_TAG.match(at.text)               # </details> right under the text, opened further up
            if block and closing and any(name == closing.group(1).lower() and n < block[0].n for name, _, n in at.open):
                end_block(at.open)
            block.append(at)
            continue
        end_block(at.open)
        if at.kind == "fence":
            nested = offset and len(at.text) - len(at.text.lstrip()) >= offset
            run, first_item, offset = None, 0, offset if nested else 0
        elif at.muted:
            run = None
    return [tuple(x[:3]) for x in found]


def once_per_stretch(findings: list, lines: list[str]) -> list:
    """One finding for each stretch of Arabic outside the RTL div, and for each table: one div fixes all its lines."""
    stretch, table = "outside-rtl-div", "table-outside-rtl-div"
    at = {rule: sorted(n for _, n, _, r, _ in findings if r == rule) for rule in (stretch, table)}
    drop, last_line = set(), {}
    for first, last, _ in runs(lines, set(at[stretch])):
        inside = [n for n in at[stretch] if first <= n <= last]
        drop.update((n, stretch) for n in inside[1:])
        last_line[inside[0]] = inside[-1]
    for n in at[table]:
        above = n - 1
        while above and TABLE_ROW.match(lines[above - 1]):
            above -= 1                                         # the first row of the table is line above + 1
        if any(above < k < n for k in at[table]):
            drop.add((n, table))
    out = []
    for path, n, level, rule, msg in findings:
        if (n, rule) in drop:
            continue
        if rule == stretch and last_line.get(n, n) > n:
            msg += f" (lines {n} to {last_line[n]})"
        out.append((path, n, level, rule, msg))
    return out


def check_text(path: str, lines: list[str], every=False):
    """The findings, as (path, line, level, rule, message). every: also each further line of a stretch of Arabic outside
    the RTL div, which is one finding otherwise."""
    findings = []

    def add(n, level, rule, msg):
        findings.append((path, n, level, rule, msg))

    arabic = arabic_lines(lines)
    flipped, loose, later = set(), set(), set()     # by line: a list that starts with Latin, a loose list, items after the first
    held = {}                                       # items with an Arabic list under them, by list
    for one in reversed(lists(lines)):              # inner lists first
        first, in_arabic = one.decided_by(), {n for n in one.items if n in arabic} | held.get(one, set())
        if in_arabic and one.holder:
            held.setdefault(one.holder[0], set()).add(one.holder[1])
        if first and in_arabic and first not in arabic and first_strong(one.items[first]) != "ar":
            flipped.add(first)
        if len(in_arabic) * 2 >= len(one.items):
            loose.update(one.loose if every else one.loose[:1])
        if not one.loose:
            later.update(n for n in one.items if n != first)
    alert = False      # inside a GitHub alert
    html_block = ""    # "html" / "quoted" inside an HTML block (up to the next blank line)
    in_pre = False     # inside <pre> in that block
    muted = set()      # lines between check-arabic: off and on
    for at in walk(lines):
        n, line, in_rtl, in_center = at.n, at.text, at.direction == "rtl", at.center
        if at.muted:
            muted.add(n)
        if at.kind in ("code", "comment"):
            if at.kind == "comment" and not QUOTE_MARKS.sub("", line).strip():
                html_block, in_pre = "", False             # a blank line in a comment
            continue

        # HTML blocks. </div> opens one too, so Markdown right under it is shown as raw text.
        inner = QUOTE_MARKS.sub("", line)
        if html_block == "quoted" and inner == line:
            html_block = ""
        block_line = inner if html_block == "quoted" else line
        if not block_line.strip():
            html_block, in_pre = "", False
        elif line == lines[n - 1]:                         # not what is left after a comment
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

        if n in loose:
            add(n, "WARN", "loose-list", "the blank line above this one makes GitHub turn the Arabic list left to right "
                "(bullets or numbers on the left): " + (
                    "write </div>, the code and <div dir=\"rtl\"> at the start of the line, not under the item, then go on "
                    "with the next number" if at.kind == "fence" else "remove the blank lines between the items"
                    if LIST_ITEM.match(line) else "go on in the same paragraph, with <br> for a new line"))
        if at.kind == "fence":
            fence = FENCE.match(line)
            html_block, in_pre = "", False
            lang = line[fence.end():].strip().split(" ")[0].lower()
            if lang in ("", "text", "txt", "plaintext"):
                # No highlighting: the block takes the direction around it.
                if in_rtl:
                    add(n, "WARN", "code-in-rtl-div", "a code block without a language inside <div dir=\"rtl\"> "
                        "shows right to left: close the div before it and open it again after it")
            else:
                # Highlighted: GitHub sets dir="auto", so the first letter in the block decides.
                letter = ""
                for x in lines[n:]:
                    if FENCE.match(x):
                        break
                    letter = next((c for c in x if ARABIC_LETTER.match(c) or LATIN_LETTER.match(c) or c == "\u200e"), "")
                    if letter:
                        break
                if letter and ARABIC_LETTER.match(letter):
                    add(n, "WARN", "code-starts-arabic", "this code block's first letter is Arabic, so it shows "
                        "right to left: start it with a Latin line (an English comment), or outside the RTL div use ```text. "
                        "In an Arabic comment, an invisible U+200E after the comment sign does it too (--fix adds it)")
                elif in_rtl and lang != "mermaid":
                    add(n, "WARN", "code-in-rtl-div-phone", "the phone app has no dir=\"auto\", so this code block "
                        "shows right to left there: close the div before it and open it again after it")
            if "mermaid" in line.lower():
                add(n, "INFO", "mermaid-phone", "Mermaid is not drawn in the GitHub phone app")
            continue

        text = CODE_SPAN.sub("", line)  # the line without inline code
        has_ar = bool(ARABIC.search(line))

        m = DIV_TAG.fullmatch(text.strip())
        if (m and (m.group(1) or "").lower() == "div" and RTL_ATTR.search(text) and n < len(lines) and lines[n].strip()
                and not lines[n].lstrip().startswith("<")):
            add(n, "ERROR", "div-blank-line",
                "leave a blank line after <div dir=\"rtl\">, or the Markdown inside is not read")

        if ALERT.match(line):
            if in_rtl:
                add(n, "ERROR", "alert-in-rtl-div",
                    "GitHub alerts inside <div dir=\"rtl\"> are not drawn: close the div before the alert and open it again "
                    "after it")
            alert = True
            continue
        if alert and not QUOTE.match(line):
            alert = False

        if arabic and STRIPPED.search(text):
            add(n, "WARN", "stripped-tag", "GitHub removes <u>, <font>, <bdi>, <bdo>, <small> and <span style>")
        if SHIELDS_ARABIC.search(text):
            add(n, "WARN", "shields-arabic", "shields.io pulls Arabic letters apart and reverses them: make the badge "
                "with code/arabic_cards.py badge")
        if in_rtl and (IMG_NO_ALT.search(text) or any(not re.search(r"\balt\s*=", t, re.I)
                                                      for t in IMG_TAG.findall(text))):
            add(n, "WARN", "picture-no-alt", "write the picture's text in alt: the phone app and screen readers show it "
                "when the picture does not load (alt=\"\" for a decoration)")
        if in_rtl and n in flipped:
            add(n, "WARN", "list-starts-ltr", "a list takes its direction from its first item, and this one starts with "
                "a Latin word, so the Arabic items turn left to right too: start it with Arabic or &rlm;")
        if in_rtl and picture_row_at(lines, n, bool(html_block)):
            add(n, "WARN", "picture-row-ltr", "pictures on one line start from the left on the website, even in the RTL "
                "div: put them in <p dir=\"rtl\">...</p>, with no blank line inside it")
        if arabic and PICTURE.search(text):
            add(n, "WARN", "phone-picture", "the GitHub phone app does not load <picture> or #gh-*-mode-only "
                "pictures: use one plain <img> that reads on dark and light")
        for m in ALIGN_RIGHT.finditer(text):
            # Only on Arabic: on this line, or in the block this tag opens. A floated <img align="right"> is fine.
            opening = text[:m.start()].rfind("<")
            tag = text[opening:text.find(">", opening) + 1]
            if tag[:4].lower() == "<img" or RTL_ATTR.search(tag):
                continue
            after = next((x for x in lines[n:] if x.strip()), "") if line.strip().endswith(">") else ""
            if has_ar or ARABIC.search(after):
                add(n, "WARN", "align-right", "align=\"right\" only moves Arabic to the right; the phone app keeps "
                    "it left to right and scrambles it: use dir=\"rtl\"")
                break

        if "<" in text:
            for m in elements_starting_ltr(lines, n):
                add(n, "WARN", "starts-ltr", f"this Arabic <{m.group(1)}> starts with a Latin word, so it reads left to right: "
                    "add dir=\"rtl\" to the tag")

        # A line that goes on from the line above is part of the same paragraph: its first letter does not decide.
        prev = lines[n - 2] if n >= 2 else ""
        continues = goes_on(line, prev)
        for number in reversed_numbers(line, prev if continues else "") if HYPHEN_NUMBER.search(line) else ():
            add(n, "WARN", "hyphen-number-rtl", f"«{number}» after an Arabic word shows its groups in reverse order: "
                "put &#x2066; before it and &#x2069; after it")

        # English lines that only quote an Arabic example are left alone by the direction checks.
        shown = shown_text(line)
        arabic_line = n in arabic

        rtl_here = in_rtl or bool(RTL_ATTR.search(text))
        runs_right = rtl_here or arabic_line and at.direction != "ltr"      # right to left, on the website at least
        for term, _, side in loose_terms(line) if runs_right else ():
            add(n, "WARN", "term-edge-rtl", f"the symbol of «{term}» moves to its other side in Arabic text: "
                f"put &lrm; {side} it")
        if not (has_ar or arabic_line and line.strip()) or names_languages(line):
            continue

        if runs_right:
            for m, mixed in loose_codes(line):
                if mixed:
                    add(n, "WARN", "code-edge-rtl", f"code {m.group(0)!s:.40} mixes Arabic and Latin, so it is "
                        "scrambled in Arabic text: put &#x2066; before it and &#x2069; after it (a left-to-right "
                        "isolate)")
                else:
                    add(n, "WARN", "code-edge-rtl", f"code {m.group(0)!s:.40} starts or ends with a symbol, which moves "
                        "to the wrong side in Arabic text: put &lrm; before and after it")
            # Digit groups split by spaces or a dash (050 123 4567, 10:30 - 11:00): in Arabic text the groups swap places.
            for m in DIGIT_GROUPS.finditer(no_code_or_tags(line)):
                if arabic_line and not LRI_END.search(line[:m.start()]) and not ARABIC_RANGE.fullmatch(m.group(0)):
                    add(n, "WARN", "digit-groups-rtl", f"«{m.group(0)}» in Arabic text shows its groups in reverse order: "
                        "put &#x2066; before it and &#x2069; after it")
            # A Latin word that ends the Arabic part joins the English after a separator (العربية على GitHub · Arabic):
            # GitHub then shows with the English. &rlm; after the Arabic part keeps it there.
            if LATIN_ACROSS.search(ADDRESS.sub("", text)):
                add(n, "WARN", "latin-across-separator", "a Latin word ending the Arabic part joins the English after "
                    "the separator: put &rlm; after the Arabic part")

        if alert and arabic_line and not rtl_here:
            add(n, "WARN", "alert-arabic-phone", "Arabic in a GitHub alert shows left to right in the phone "
                "app: write it as > <p dir=\"rtl\">...</p>")
        # dir="ltr" around the line: the author wants it left to right (one name in a list of languages).
        if (arabic_line and not alert and not at.direction and not in_center and not TABLE_ROW.match(line)
                and not RTL_ATTR.search(text)):
            add(n, "WARN", "outside-rtl-div",
                "Arabic outside <div dir=\"rtl\">: the GitHub phone app shows it left to right. Put the section in the div, "
                "with a blank line after each tag")
        if ((in_center or CENTER_ATTR.search(text)) and not rtl_here and ARABIC_LETTER.search(shown)
                and (LATIN_LETTER.search(shown) or FINAL_MARK.search(shown))):
            add(n, "WARN", "center-mixed-phone", "a centered line that mixes Arabic and Latin, or ends with a full stop, has "
                "no direction in the phone app and comes out scrambled: give its element dir=\"rtl\" (<h4 dir=\"rtl\">)")
        if QUOTE.match(line) and arabic_line and not alert:
            add(n, "WARN", "quote", "the bar of a > quote stays on the left of Arabic text: write a normal paragraph, or an alert "
                "for a note")
        if TASK.match(line) and arabic_line:
            add(n, "WARN", "task-list", "task-list checkboxes cover Arabic words in the GitHub phone app: write \u2714 and \u2718 in "
                "a normal list")
        if FOOTNOTE.search(text) and arabic_line:
            add(n, "WARN", "footnote", "GitHub's footnote list is left to right: make Arabic footnotes by hand (guide, section 5)")
        if TABLE_ROW.match(line) and not in_rtl and arabic_line:
            add(n, "WARN", "table-outside-rtl-div",
                "Arabic table outside <div dir=\"rtl\">: its first column is on the left. Put it in the div")
        for m in ITALIC_TAG.finditer(text):
            if ARABIC.search(m.group(2)):
                add(n, "WARN", "italic", "Arabic has no italic, the browser only slants it: use bold")
        if not TABLE_ROW.match(line):
            body = LEADING_MARKUP.sub("", text, count=1)                          # not the "* " of a list item
            slanted = [m.group(1) or m.group(2) or "" for m in ITALIC_MD.finditer(body)]
            slanted += [m.group(2) for m in BOLD_ITALIC.finditer(body)]
            for part in slanted:
                if ARABIC.search(part):
                    add(n, "WARN", "italic", "Arabic has no italic, the browser only slants it: use bold")
        if arabic_line:
            for m in CODE_SPAN.finditer(line):
                if ARABIC.search(m.group(1)):
                    add(n, "INFO", "arabic-in-code", "Arabic in the code font looks thin and spaced out")
        if MATH_INLINE.search(text) or "$$" in text:
            add(n, "INFO", "math-phone", "math is not drawn in the GitHub phone app")

        stripped = LEADING_MARKUP.sub("", line, count=1)
        if re.match("^(&rlm;|\\u200f)\\$", stripped, re.I) and MATH_INLINE.match(stripped, stripped.index("$")):
            add(n, "ERROR", "rlm-math", "write &rlm; then a space before the math: &rlm;$ stops the math from rendering")
        elif (arabic_line and not continues and n not in later and not RLM_START.match(stripped) and not TABLE_ROW.match(line)
              and not HTML_BLOCK.match(line) and not line.lstrip().startswith("$$")):
            kind = first_strong(line)
            if kind in ("latin", "math"):
                emoji = unicodedata.bidirectional(stripped[:1] or " ") == "L" and not LATIN_LETTER.match(stripped)
                what = ("a flag or an emoji made of letters, which counts as Latin" if emoji or SHORTCODE.match(stripped)
                        else "a Latin word" if kind == "latin" else "math")
                fix = "&rlm;" if kind == "latin" else "&rlm; (with a space after it)"
                add(n, "WARN", "starts-ltr",
                    f"Arabic line starts with {what}, so it reads left to right: start it with {fix}")
    findings = [f for f in findings if f[1] not in muted]
    return findings if every else once_per_stretch(findings, lines)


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
    findings = []
    for at in walk(lines) if words else ():
        if at.kind == "text" and not at.muted:
            text = re.sub(r"`[^`]*`|" + ADDRESS.pattern + r"|<[^>]*>|\u00ab[^\u00bb]*\u00bb", " ", at.text)
            text = MARKS.sub("", text)
            findings += [(path, at.n, "WORD", "glossary-word", f"\u00ab{word}\u00bb: for {term} the glossary has \u00ab{use}\u00bb")
                         for rx, word, use, term in words if rx.search(text)]
    return findings


def files_from(args):
    for a in args:
        p = pathlib.Path(a)
        found = sorted(glob.glob(a, recursive=True)) if glob.has_magic(a) and not p.exists() else []
        if found:                                              # *.md: cmd, PowerShell and the Action leave it to us
            yield from files_from(found)
        elif p.is_dir():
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


def read_lines(path) -> tuple[list[str], str]:
    """The lines of a file and its line ending. Only a real line ending counts, so the numbers match GitHub's."""
    text = pathlib.Path(path).read_bytes().decode("utf-8-sig")
    end = "\r\n" if "\r\n" in text else "\n"
    return text.replace("\r\n", "\n").split("\n"), end


def repair(path, lines: list[str], end: str) -> list[str]:
    """--fix: repair the file in place (its line ending and byte order mark stay) and return its lines."""
    from fix_arabic_md import fix_text
    new = fix_text(lines)
    before, after = (sum(x[2] in ("ERROR", "WARN") for x in check_text("", y)) for y in (lines, new))
    if new != lines:
        mark = b"\xef\xbb\xbf" if path.read_bytes().startswith(b"\xef\xbb\xbf") else b""
        path.write_bytes(mark + end.join(new).encode("utf-8"))
    print(f"{path}: {before - after} of {before} findings repaired" + (f", {after} left for you" if after else ""))
    return new


# Someone has to choose what to write instead: --fix leaves these.
NOT_REPAIRED = {"cannot-read", "quote", "italic", "task-list", "footnote", "phone-picture", "stripped-tag", "shields-arabic",
                "picture-no-alt"}


def summary(files: int, found: list, paths: list, fixed: bool) -> str:
    """The last line. found: the (level, rule) of each finding."""
    if not files:
        return f"no .md files in {' '.join(paths)}"
    counts = [(sum(level == x for level, _ in found), word) for x, word in (("ERROR", "error"), ("WARN", "warning"))]
    said = ", ".join(f"{n} {word}{'s' * (n > 1)}" for n, word in counts if n) or "no problems"
    more = not fixed and any(level in ("ERROR", "WARN") and rule not in NOT_REPAIRED for level, rule in found)
    return f"{files} file{'s' * (files > 1)} checked: {said}" + (" (--fix repairs most of them)" if more else "")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--no-info", action="store_true", help="hide INFO lines")
    ap.add_argument("--fix", action="store_true", help="change the files: repair what can be repaired")
    ap.add_argument("--github", action="store_true", help="also print GitHub Actions commands that mark each line")
    ap.add_argument("--words", action="store_true", help="also advise on words the glossary replaced")
    ap.add_argument("--glossary", default=GLOSSARY, help="glossary for --words (default: this repo's docs/glossary.md)")
    args = ap.parse_args(argv)
    if args.words and not pathlib.Path(args.glossary).is_file():
        ap.error(f"--words needs the glossary, and {args.glossary} is not there: run it from a clone of the whole repo, "
                 "or give --glossary FILE")
    words = load_words(args.glossary) if args.words else []
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    found, files = [], 0
    for f in files_from(args.paths):
        files += 1
        try:
            lines, end = read_lines(f)
            if args.fix:
                lines = repair(f, lines, end)
        except (OSError, UnicodeDecodeError) as e:
            print(f"{f}: ERROR cannot read: {e}", file=sys.stderr)
            if args.github:
                print(github_command(f.as_posix(), 1, "ERROR", "cannot-read", str(e)))
            found.append(("ERROR", "cannot-read"))
            continue
        for path, n, level, rule, msg in check_text(str(f), lines) + check_words(str(f), lines, words):
            if level == "INFO" and args.no_info:
                continue
            found.append((level, rule))
            print(f"{path}:{n}: {level} {rule}: {msg}")
            if args.github:
                print(github_command(f.as_posix(), n, level, rule, msg))
    sys.stdout.flush()                                         # the last line stays last where both go to one place
    print(summary(files, found, args.paths, args.fix), file=sys.stderr)
    return int(any(level in ("ERROR", "WARN") for level, _ in found))


if __name__ == "__main__":
    sys.exit(main())
