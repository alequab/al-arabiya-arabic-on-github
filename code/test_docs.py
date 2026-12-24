"""Checks that the docs agree with each other and with the tools:  python code/test_docs.py

- every relative link, #anchor and picture leads somewhere;
- the number of tests (T1-T54, S1-S15) is the same wherever it is written;
- the Arabic and English guides have the same sections, and each section links to the same tests and shows the same code.
"""
import functools
import html
import pathlib
import re
import sys
import unicodedata
import unittest
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "code"))
from check_arabic_md import FENCE, MUTE  # noqa: E402

PAGES = sorted(p for p in ROOT.rglob("*.md") if not {".git", ".tmp", "node_modules"} & set(p.relative_to(ROOT).parts))
REPO = "https://github.com/alequab/al-arabiya-arabic-on-github/blob/main/"
LINK = re.compile(r"\]\(([^)\s]+)\)|<(?:a|img|source)\b[^>]*?\b(?:href|src|srcset)=\"([^\"]+)\"", re.I)


def read(path):
    return pathlib.Path(ROOT, path).read_text(encoding="utf-8-sig")


def lines_of(text):
    """(line, code) for each line; code is True inside a fenced code block and on its fences."""
    fence = None
    for line in text.splitlines():
        m = FENCE.match(line)
        if fence:
            closes = m and m.group(1).startswith(fence[0]) and not line[m.end():].strip() and m.start(1) <= fence[1] + 3
            yield line, True
            fence = None if closes else fence
        elif m and "`" not in line[m.end():]:
            fence = m.group(1), m.start(1)
            yield line, True
        else:
            yield line, False


def slug(heading):
    """GitHub's anchor for a heading: letters, marks, digits, _ and - stay, spaces become hyphens."""
    s = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", heading)
    s = html.unescape(re.sub(r"<[^>]+>", "", s)).strip().lower()
    keep = (c for c in s if c in " -" or unicodedata.category(c)[0] in "LM" or unicodedata.category(c) in ("Nd", "Pc"))
    return "".join(keep).replace(" ", "-")


@functools.cache
def anchors(path):
    found = set()
    for line, code in lines_of(path.read_text(encoding="utf-8-sig")):
        if code:
            continue
        found.update(re.findall(r"<a\b[^>]*\b(?:name|id)=\"([^\"]+)\"", line))
        m = re.match(r"^ {0,3}#{1,6}\s+(.*?)\s*#*\s*$", line) or re.match(r"^\s*<h[1-6]\b[^>]*>(.*?)</h[1-6]>", line, re.I)
        if m:
            base = name = slug(m.group(1))
            k = 0
            while name in found:                               # a second heading with the same words gets -1
                k += 1
                name = f"{base}-{k}"
            found.add(name)
    return found


def sections(path):
    """[level, heading, tests linked, code blocks] for each heading of a page."""
    out, block = [[0, "(top)", set(), []]], None
    for line, code in lines_of(read(path)):
        if code:
            block = (block or []) + [line.strip()]
            continue
        if block:
            out[-1][3].append("\n".join(block))
            block = None
        m = re.match(r"^(#{1,6})\s+(.*)", line)
        if m:
            out.append([len(m.group(1)), m.group(2), set(), []])
        out[-1][2].update(re.findall(r"tests/\w+\.md#(\w+)", line))
    return out


class Links(unittest.TestCase):
    def test_links(self):
        broken = []
        for page in PAGES:
            mute = False
            for n, (line, code) in enumerate(lines_of(page.read_text(encoding="utf-8-sig")), 1):
                m = MUTE.search(line)
                mute = m.group(1).lower() == "off" if m else mute
                if code or mute:
                    continue
                for link in LINK.finditer(re.sub(r"`[^`]*`", "", line)):
                    url = html.unescape(link.group(1) or link.group(2))
                    local = url.removeprefix(REPO)
                    if re.match(r"[a-z]+:", local):
                        continue
                    name, _, anchor = urllib.parse.unquote(local).partition("#")
                    target = page if not name else (ROOT if url.startswith(REPO) else page.parent) / name
                    where = f"{page.relative_to(ROOT).as_posix()}:{n}: {url}"
                    if not target.exists():
                        broken.append(where)
                    elif (anchor and target.suffix == ".md" and not anchor.startswith("gh-")
                          and anchor not in anchors(target.resolve())):
                        broken.append(where)
        self.assertEqual(broken, [])


class Numbers(unittest.TestCase):
    def count(self, page, letter):
        found = [int(x) for x in re.findall(rf"^### {letter}(\d+)$", read(page), re.M)]
        self.assertEqual(found, list(range(1, len(found) + 1)), page)
        return len(found)

    def test_ranges(self):
        for page, letter in (("tests/lab.md", "T"), ("tests/styles.md", "S")):
            last = self.count(page, letter)
            for path in [*PAGES, ROOT / "llms.txt"]:
                for m in re.finditer(rf"\b{letter}1\b(?:`?[–…-]`?| to | إلى ){letter}(\d+)", path.read_text(encoding="utf-8")):
                    self.assertEqual(int(m.group(1)), last, f"{path.name}: {m.group(0)}")

    def test_lab_index_and_badge(self):
        last = self.count("tests/lab.md", "T")
        index = next(x for x in read("tests/lab.md").splitlines() if x.startswith("[T1](#t1)"))
        self.assertEqual(re.findall(r"\[T(\d+)\]\(#t(\d+)\)", index), [(str(i), str(i)) for i in range(1, last + 1)])
        self.assertIn(f"الاختبارات: {last} · Tests: {last}", read("README.md"))
        self.assertIn(f"الاختبارات: {last}</title>", read("docs/assets/badges/tests.svg"))
        for text in re.findall(r"T\d+", read("CONTRIBUTING.md")):
            self.assertEqual(text, f"T{last + 1}", "CONTRIBUTING.md names the next test")


class Twins(unittest.TestCase):
    def test_guides(self):
        for name in ("guide", "translation"):
            en, ar = sections(f"docs/en/{name}.md"), sections(f"docs/ar/{name}.md")
            self.assertEqual([x[0] for x in en], [x[0] for x in ar], f"{name}: headings")
            for a, b in zip(en, ar):
                self.assertEqual(a[2], b[2], f"{name}: tests linked in «{a[1]}»")
                self.assertEqual(a[3], b[3], f"{name}: code in «{a[1]}»")

    def test_readme(self):
        ar, en = read("README.md").split('<a name="english"></a>')
        for what in (r"^\|", r"^\d+\. ", r"^#{3,4} ", r"^```"):
            self.assertEqual(len(re.findall(what, ar, re.M)), len(re.findall(what, en, re.M)), what)


if __name__ == "__main__":
    unittest.main(verbosity=1)
