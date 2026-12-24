"""Tests for the tools in code/ (the picture tools offline, without fonts):  python code/test_tools.py"""
import contextlib
import io
import pathlib
import re
import sys
import tempfile
import unittest
import unittest.mock
import urllib.error
import xml.dom.minidom

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import arabic_cards  # noqa: E402
import arabic_text  # noqa: E402
import ornaments  # noqa: E402
import typing_svg  # noqa: E402
from check_arabic_md import GLOSSARY, check_text, check_words, first_strong, github_command, load_words, main  # noqa: E402
from fix_arabic_md import fix_text  # noqa: E402


def rules(md: str, outside: bool = False):
    """Rule hits; the outside-rtl-div warning only when asked, so the other tests can stay short."""
    return [(n, rule) for _, n, _, rule, _ in check_text("t.md", md.split("\n"))
            if outside or rule != "outside-rtl-div"]


class FirstStrong(unittest.TestCase):
    def test_cases(self):
        self.assertEqual(first_strong("هذا سطر"), "ar")
        self.assertEqual(first_strong("GitHub هو الموقع"), "latin")
        self.assertEqual(first_strong("2026 هو العام"), "ar")          # digits don't count
        self.assertEqual(first_strong("✔ تم الحفظ"), "ar")              # emoji don't count
        self.assertEqual(first_strong("`gh` هي الأداة"), "latin")      # code text counts
        self.assertEqual(first_strong("[GitHub](https://x) هو"), "latin")
        self.assertEqual(first_strong("[النظام](https://x.com) هو"), "ar")  # the URL doesn't count
        self.assertEqual(first_strong("$V=IR$ هي المعادلة"), "math")
        self.assertEqual(first_strong("- README في أول البند"), "latin")
        self.assertEqual(first_strong("## البدء السريع"), "ar")


class Checker(unittest.TestCase):
    def test_starts_ltr(self):
        self.assertIn((1, "starts-ltr"), rules("GitHub هو الموقع."))
        self.assertEqual(rules("&rlm;GitHub هو الموقع."), [])
        self.assertEqual(rules("2026 هو العام."), [])
        self.assertEqual(rules("English only line."), [])

    def test_math(self):
        self.assertIn((1, "rlm-math"), rules("&rlm;$V$ هي المعادلة."))
        self.assertNotIn((1, "starts-ltr"), rules("&rlm; $V$ هي المعادلة."))
        self.assertIn((1, "starts-ltr"), rules("$V$ هي المعادلة."))

    def test_div_and_blocks(self):
        md = '<div dir="rtl">\n\nنص\n\n```\ncode\n```\n\n> [!NOTE]\n> ملاحظة\n\n</div>'
        r = rules(md)
        self.assertIn((5, "code-in-rtl-div"), r)
        # A block with a language takes its direction from its first letter; the div does not matter.
        self.assertNotIn((3, "code-in-rtl-div"), rules('<div dir="rtl">\n\n```powershell\ngh repo view\n```\n\n</div>'))
        # ... but the phone app has no dir="auto", so the block takes the div's direction there.
        self.assertIn((3, "code-in-rtl-div-phone"), rules('<div dir="rtl">\n\n```powershell\ngh repo view\n```\n\n</div>'))
        self.assertIn((1, "code-starts-arabic"), rules("```markdown\nجملة\n```"))
        self.assertEqual(rules("```markdown\n<!-- note -->\nجملة\n```"), [])
        self.assertEqual(rules("```text\nجملة\n```"), [])
        self.assertIn((9, "alert-in-rtl-div"), r)
        self.assertIn((1, "div-blank-line"), rules('<div dir="rtl">\nنص\n</div>'))
        self.assertNotIn((9, "alert-in-rtl-div"), rules('<div dir="rtl">\n\nنص\n\n</div>\n\n\n\n> [!NOTE]\n> ملاحظة'))

    def test_outside_rtl_div(self):
        self.assertIn((1, "outside-rtl-div"), rules("نص عربي", outside=True))
        self.assertEqual(rules('<div dir="rtl">\n\nنص عربي\n\n</div>', outside=True), [])
        self.assertEqual(rules('<div align="center">\n\nنص عربي\n\n</div>', outside=True), [])
        self.assertEqual(rules('<p dir="rtl">نص عربي</p>', outside=True), [])
        self.assertEqual(rules("English with one word عربي here", outside=True), [])

    def test_phone_rules(self):
        self.assertIn((2, "alert-arabic-phone"), rules("> [!NOTE]\n> ملاحظة عربية"))
        self.assertEqual(rules('> [!NOTE]\n> <p dir="rtl">ملاحظة عربية</p>'), [])
        self.assertEqual(rules('> [!TIP]\n> <div dir="rtl">\n>\n> نصيحة عربية\n>\n> </div>'), [])
        self.assertIn((3, "phone-picture"), rules('نص\n\n<picture><img src="a.png" alt="x"></picture>'))
        self.assertIn((1, "phone-picture"), rules('<img src="a.png#gh-dark-mode-only" alt="x">\n\nنص'))
        self.assertEqual(rules('# Title\n\n<picture><img src="a.png" alt="x"></picture> <u>x</u>'), [])   # no Arabic in the file
        self.assertEqual(rules("mention `<picture>` in code"), [])
        self.assertIn((1, "align-right"), rules('<p align="right">نص عربي</p>'))

    def test_code_edges(self):
        div = '<div dir="rtl">\n\n{}\n\n</div>'
        self.assertIn((3, "code-edge-rtl"), rules(div.format("ابدأ بالعلامة `&rlm;` هنا")))
        self.assertIn((3, "code-edge-rtl"), rules(div.format("ضع <code>&lt;div&gt;</code> هنا")))
        self.assertEqual(rules(div.format("ابدأ بالعلامة &lrm;`&rlm;`&lrm; هنا")), [])
        self.assertEqual(rules(div.format("شغّل `README.md` هنا")), [])      # letters at both ends
        self.assertEqual(rules("An English line with `&rlm;` and عربي"), [])  # not in a right-to-left part
        mixed = "اللون &lrm;`$x\\text{نص}$`&lrm; هنا"                       # Arabic and Latin inside the code
        self.assertIn((3, "code-edge-rtl"), rules(div.format(mixed)))
        self.assertNotIn((3, "code-edge-rtl"),
                         rules(div.format(mixed.replace("&lrm;`", "&#x2066;`").replace("`&lrm;", "`&#x2069;"))))

    def test_review_fixes(self):
        div = '<div dir="rtl">\n\n{}\n\n</div>'
        # &rlm; after an emoji or inside bold is a strong right-to-left letter
        self.assertEqual(rules(div.format("✔ &rlm;GitHub هو الموقع.")), [])
        # $ with no closing $ is not math
        self.assertNotIn((3, "starts-ltr"), rules(div.format("$20 هو السعر.")))
        # an inline tag at the start does not hide a Latin first letter
        self.assertIn((3, "starts-ltr"), rules(div.format("<b>GitHub</b> هو الموقع.")))
        # tag attributes are not counted as Latin letters
        self.assertIn((1, "outside-rtl-div"), rules('<p align="center">مرحبًا بكم</p>', outside=True))
        # align="right" on English or on a floated picture is fine
        self.assertEqual(rules('<p align="right">English text</p>\n\nMore'), [])
        self.assertEqual(rules('<img src="a.png" align="right" alt="x">\n\nنص'), [])
        # mixed Arabic/Latin code is reported even when both ends are letters
        self.assertIn((3, "code-edge-rtl"), rules(div.format("الوسم &lrm;`v1.2.0-إصدار`&lrm; هنا")))
        # <small> is removed by GitHub
        self.assertIn((1, "stripped-tag"), rules("<small>نص</small>"))
        # a multi-line <td dir="rtl"> and <table dir="rtl"> count as right to left
        self.assertEqual(rules('<table dir="rtl">\n<tr>\n<td>\n\nنص عربي\n\n</td>\n</tr>\n</table>', outside=True), [])
        # <div dir="ltr"> inside an RTL div is left to right
        self.assertNotIn((5, "code-edge-rtl"), rules('<div dir="rtl">\n\n<div dir="ltr">\n\nكلمة `&rlm;` هنا\n\n</div>\n\n</div>'))
        # fences under a list item and inside a quote are code
        self.assertEqual(rules("1. step\n\n    ```text\n    GitHub هو\n    ```"), [])
        self.assertEqual(rules("> ```text\n> GitHub هو\n> ```"), [])
        # the first letter is searched in the whole block, not only its first line
        self.assertIn((1, "code-starts-arabic"), rules('```json\n{\n  "الاسم": 1\n}\n```'))
        # italic is checked in list items too
        self.assertIn((1, "italic"), rules("- هذا *مائل* هنا"))
        # a table row is not a separator case
        self.assertNotIn((3, "latin-across-separator"), rules(div.format("| اسم GitHub | English |")))
        # HTML comments are not shown
        self.assertEqual(rules("<!--\nنص عربي في تعليق\n-->", outside=True), [])
        # a wrapped paragraph: the second line does not decide the direction
        self.assertNotIn((4, "starts-ltr"), rules(div.format("هذا سطر عربي طويل\nGitHub يكمله.")))
        # centered mixed line with no dir
        self.assertIn((3, "center-mixed-phone"), rules('<div align="center">\n\nالعربية على GitHub\n\n</div>'))
        # math in a mostly-English or display line is still noted
        self.assertIn((1, "math-phone"), rules("$$\\text{السرعة} = \\frac{d}{t}$$"))

    def test_review2_fixes(self):
        div = '<div dir="rtl">\n\n{}\n\n</div>'
        # text after a fence inside a quote is still checked
        self.assertIn((5, "starts-ltr"), rules('> ```text\n> x\n> ```\n\nGitHub هو الموقع.'))
        # a deeper fence inside a fenced block does not close it
        md = "```markdown\n1. step\n\n    ```text\n    x\n    ```\n```\n\nGitHub هو الموقع."
        self.assertIn((9, "starts-ltr"), rules(md))
        # a comment opener inside a code block does not hide the rest
        self.assertIn((5, "starts-ltr"), rules("```html\n<!-- x\n```\n\nGitHub هو الموقع."))
        # text after --> on the same line is checked
        self.assertIn((1, "outside-rtl-div"), rules("<!-- note --> نص عربي هنا", outside=True))
        # align="center" on the element itself
        self.assertIn((1, "center-mixed-phone"), rules('<h1 align="center">مشروعي على GitHub · My project</h1>'))
        # an unclosed <td dir="rtl"> ends with its </table>
        md = '<table>\n<tr>\n<td dir="rtl">\n\nنص\n\n</tr>\n</table>\n\nنص عربي بعده'
        self.assertIn((10, "outside-rtl-div"), rules(md, outside=True))
        # a multi-line <p dir="rtl"> and a one-line <td dir="rtl"> after another tag
        self.assertEqual(rules('<p dir="rtl">\nنص عربي\n</p>', outside=True), [])
        self.assertEqual(rules('<tr><td dir="rtl">نص عربي</td></tr>', outside=True), [])
        # every line of an alert is checked, not only the first
        md = '> [!NOTE]\n> <p dir="rtl">نص أول</p>\n> نص ثان بلا وسم'
        self.assertIn((3, "alert-arabic-phone"), rules(md))
        # a heading right under a text line still decides its own direction
        self.assertIn((4, "starts-ltr"), rules(div.format("نص عربي\n## GitHub عنوان القسم الطويل")))
        # emoji shortcodes and isolated text do not count
        self.assertEqual(rules(div.format(":rocket: ابدأ الآن")), [])
        self.assertEqual(rules(div.format("&#x2066;README.md&#x2069; هو الملف.")), [])
        # &rlm; before a price is not math
        self.assertNotIn((3, "rlm-math"), rules(div.format("&rlm;$20 هو السعر")))
        # math quoted in code is not math
        self.assertNotIn((3, "math-phone"), rules(div.format("اكتب &lrm;`$x$`&lrm; للمعادلة")))
        # a date and time are one group
        found = [m for _, _, _, r, m in check_text("t", div.format("الموعد 2026-11-27 10:30 هنا").split("\n"))
                 if r == "digit-groups-rtl"]
        self.assertIn("2026-11-27 10:30", found[0])

    def test_review3_fixes(self):
        # inline code made of three backticks at the start of a line is not a code fence
        self.assertIn((3, "starts-ltr"), rules("```x``` مثال عربي هنا\n\nGitHub هو الموقع."))
        # a closing tag also closes what was left open inside it (<p> needs no closing tag)
        md = '<div dir="rtl">\n\n<p align="center">\nنص\n\n</div>\n\nنص عربي بعده'
        self.assertIn((8, "outside-rtl-div"), rules(md, outside=True))
        # bold and italic together is still italic
        self.assertIn((1, "italic"), rules("هذا ***نص مهم*** هنا"))
        self.assertNotIn((1, "italic"), rules("هذا **نص مهم** هنا"))

    def test_digit_groups(self):
        div = '<div dir="rtl">\n\n{}\n\n</div>'
        self.assertIn((3, "digit-groups-rtl"), rules(div.format("اتصل على 050 123 4567 الآن.")))
        self.assertIn((3, "digit-groups-rtl"), rules(div.format("الدوام من 10:30 - 11:00 صباحًا.")))
        self.assertEqual(rules(div.format("اتصل على &#x2066;050 123 4567&#x2069; الآن.")), [])
        self.assertEqual(rules(div.format("الإصدار 1.2.0 في عام 2026.")), [])   # single numbers are fine
        self.assertEqual(rules(div.format("الجديد في v7.2 — 19 ميزة")), [])           # a version, then a number
        found = [m for _, _, _, r, m in check_text("t", div.format("الرقم 050 123 4567 هنا").split("\n"))
                 if r == "digit-groups-rtl"]
        self.assertIn("050 123 4567", found[0])                                    # the whole number

    def test_hyphen_numbers(self):
        """Each case measured in the browser, on GitHub's own HTML (2026-12-23)."""
        def hits(md):
            return [r for _, r in rules('<div dir="rtl">\n\n' + md + "\n\n</div>") if r == "hyphen-number-rtl"]
        for md in ("صدر في 2026-01-05 اليوم", "الهاتف 050-123-4567 اليوم", "صدر في 2026-01 اليوم",
                   "صدر في **2026-01-05** اليوم", "صدر في `2026-01-05` اليوم", "صدر في [2026-01-05](https://x.com)",
                   "- صدر في 2026-01-05", "| صدر 2026-01-05 | GitHub |", "صدر اليوم\n2026-01-05 هنا"):
            self.assertEqual(hits(md), ["hyphen-number-rtl"], md)
        for md in ("2026-01-05 صدر اليوم", "صدر في &rlm;2026-01-05 اليوم", "صدر في &lrm;2026-01-05&lrm; اليوم",
                   "صدر في &#x2066;2026-01-05&#x2069; اليوم", "صدر إصدار GitHub 2026-01-05 اليوم",
                   "صدر في 05/01/2026 اليوم", "صدر اليوم<br>2026-01-05 هنا", "| صدر | 2026-01-05 |",
                   'صدر في <span dir="ltr">2026-01-05</span> اليوم', "الصفحات 1-5 من عام 2025-2026",
                   "صدر [هنا](https://x.com/2026-01-05)"):
            self.assertEqual(hits(md), [], md)
        self.assertEqual(rules("صدر 2026-01-05 مع\nGitHub 2026-01-05"), [(1, "hyphen-number-rtl")])   # once, on its line
        self.assertIn((1, "hyphen-number-rtl"), rules("English الاسم 2026-01-05 text"))   # left-to-right lines too

    def test_picture_rows(self):
        """Each case measured in the browser, on GitHub's own HTML (2026-12-23)."""
        def hits(md):
            return [r for _, r in rules('<div dir="rtl">\n\n' + md + "\n\n</div>") if r == "picture-row-ltr"]
        a, b = '<img src="1.svg" alt="أ">', '<img src="2.svg" alt="ب">'
        for md in ("![أ](1.svg) ![ب](2.svg)", "[![أ](1.svg)](x) [![ب](2.svg)](y)", f"{a} {b}",
                   f'<p align="center">{a} {b}</p>', f'<p align="center">\n{a}\n{b}\n</p>', f"<h3>{a} {b}</h3>",
                   f'<a href="x">{a}</a> <a href="y">{b}</a>', '<p dir="rtl">\n\n![أ](1.svg) ![ب](2.svg)\n\n</p>',
                   "![أ](1.svg)\n![ب](2.svg)", "- ![أ](1.svg) ![ب](2.svg)", f"- {a}\n- {a} {b}"):
            self.assertEqual(hits(md), ["picture-row-ltr"], md)
        for md in (f'<p dir="rtl">{a} {b}</p>', f'<p align="center" dir="rtl">\n{a} {b}\n</p>', f"{a}\n{b}", a,
                   f"{a}<br>{b}", "&rlm;![أ](1.svg) ![ب](2.svg)", f'<div align="center">\n{a} {b}\n</div>',
                   f"| {a} {b} | نص |", f"{a}\n\n{b}", f"صورتان {a} {b}",
                   f"- {a} {b}\n- نص", f"- {a}\n- {b}"):
            self.assertEqual(hits(md), [], md)
        self.assertEqual(rules(f"{a} {b}"), [])                                      # outside the RTL div: English

    def test_latin_across_separator(self):
        self.assertIn((1, "latin-across-separator"), rules('<h4 dir="rtl">العربية على GitHub · Arabic on GitHub</h4>'))
        self.assertEqual(rules('<h4 dir="rtl">العربية على GitHub&rlm; · Arabic on GitHub</h4>'), [])

    def test_list_starts_ltr(self):
        def hit(md):
            return (3, "list-starts-ltr") in rules('<div dir="rtl">\n\n' + md + "\n\n</div>")
        self.assertTrue(hit("- GitHub\n- هذا بند عربي"))
        self.assertTrue(hit("1. [Docs](x)\n2. هذا بند عربي"))
        self.assertFalse(hit("- &rlm;GitHub\n- هذا بند عربي"))
        self.assertFalse(hit("- 2026\n- هذا بند عربي"))                   # a number does not decide
        self.assertFalse(hit("- One\n- Two"))
        self.assertFalse(hit("- هذا بند عربي\n- GitHub"))
        self.assertFalse(hit("- GitHub هو الموقع\n- بند"))                # starts-ltr reports it

    def test_letter_emoji(self):
        """Flags and emoji made of letters are left-to-right letters; other emoji are not letters (T54)."""
        def hits(line):
            return [r for _, r in rules('<div dir="rtl">\n\n' + line + "\n\n</div>")]
        for start in ("\U0001f1f5\U0001f1f8", "\U0001f195", "\u2139\ufe0f", ":new:", ":palestinian_territories:", "\U0001f170"):
            self.assertEqual(hits(f"{start} سطر عربي هنا"), ["starts-ltr"], start)
            self.assertEqual(hits(f"&rlm;{start} سطر عربي هنا"), [], start)
        for start in ("\U0001f680", "\u2705", ":rocket:", "1\ufe0f\u20e3", "\u26a0\ufe0f"):
            self.assertEqual(hits(f"{start} سطر عربي هنا"), [], start)

    def test_later_items(self):
        """GitHub puts dir="auto" on the list, not on its items: only the first letter in it counts (T4, T53)."""
        def hits(md):
            return [r for _, r in rules('<div dir="rtl">\n\n' + md + "\n\n</div>")]
        self.assertEqual(hits("- هذا بند عربي\n- GitHub هو الموقع"), [])
        self.assertEqual(hits("- GitHub هو الموقع\n- هذا بند عربي"), ["starts-ltr"])
        self.assertEqual(hits("- 2026\n- GitHub هو الموقع\n- هذا بند عربي"), ["starts-ltr"])
        self.assertEqual(hits("- هذا بند عربي\n  - Python لغة برمجة\n  - بند داخلي"), ["starts-ltr"])    # its own list
        self.assertEqual(hits("- هذا بند عربي\n  - Python\n  - بند داخلي"), ["list-starts-ltr"])
        self.assertEqual(hits("- Linux\n  - هذا بند عربي\n- Windows\n  - هذا بند عربي"), ["list-starts-ltr"])   # Arabic under it
        self.assertEqual(hits("- **Linux:**\n  افتح الطرفية واكتب الأمر"), ["starts-ltr"])                    # one paragraph
        self.assertEqual(hits("<bdi>GitHub</bdi> هو الموقع"), ["stripped-tag", "starts-ltr"])
        self.assertEqual(hits("هذه فقرة عربية\nGitHub يكملها\n- بند\n- GitHub هو الموقع"), [])

    def test_loose_list(self):
        def hits(md):
            return [n - 2 for n, r in rules('<div dir="rtl">\n\n' + md + "\n\n</div>") if r == "loose-list"]
        self.assertEqual(hits("- بند\n\n- بند\n\n- بند"), [3])                            # once for each list
        self.assertEqual(hits("1. خطوة:\n\n   وشرح الخطوة هنا.\n2. خطوة"), [3])
        self.assertEqual(hits("1. خطوة:\n\n   ```sh\n   ls\n   ```\n2. خطوة"), [3])
        self.assertEqual(hits("- بند\n\n  - بند داخلي\n- بند"), [3])
        self.assertEqual(hits("- بند\n  - بند داخلي\n\n- بند"), [4])
        self.assertEqual(rules("- بند\n\n- بند"), [(3, "loose-list")])                       # outside the div too
        for fine in ("- بند\n- بند\n\nفقرة بعد القائمة", "- بند\n\n1. قائمة أخرى\n2. بند", "- بند طويل\nيكمل هنا\n- بند",
                     "1. خطوة:\n   ```sh\n   ls\n   ```\n2. خطوة", "- One\n\n- Two\n\n- Three"):
            self.assertEqual(hits(fine), [], fine)

    def test_symbols_at_the_edge(self):
        """C++ in right-to-left text shows as ++C (T52)."""
        def hits(line):
            return [m.split("»")[0].split("«")[1] + (" <" if "before" in m else " >") for _, _, _, r, m in
                    check_text("t.md", ['<div dir="rtl">', "", line, "", "</div>"]) if r == "term-edge-rtl"]
        self.assertEqual(hits("مكتوب بلغة C++ وليس C# هنا."), ["C++ >", "C# >"])
        self.assertEqual(hits("يتطلب Python 3.10+ أو Node.js 18+."), ["Python 3.10+ >", "Node.js 18+ >"])
        self.assertEqual(hits("مبني على .NET 8 والملف .env"), [".NET <", ".env <"])
        self.assertEqual(hits("الخيار --help أو -h من @user في /etc/hosts"), ["--help <", "-h <", "@user <", "/etc/hosts <"])
        self.assertEqual(hits("| C++ | Python 3.10+ |"), ["C++ >", "Python 3.10+ >"])            # cells have no direction of their own
        self.assertEqual(hits("نسبة CPU 90% الآن"), ["CPU 90% >"])
        self.assertEqual(hits("لغة **C++** و[.NET](x) هنا"), ["C++ >", ".NET <"])
        self.assertEqual(hits("نموذج 70B+ مع و.NET ولـ@user"), ["70B+ >", ".NET <", "@user <"])                # و joins the word
        self.assertEqual(hits("يعمل على glibc 2.34+ (Fedora أو أحدث) الآن"), ["glibc 2.34+ >"])     # brackets with Arabic inside
        for fine in ("لغة C++&lrm; هنا", "لغة C++ (Linux) هنا", "على &lrm;.NET 8 هنا", "لغة C++17 هنا", "لغة C++ API هنا", "لغة C/C++/CLI هنا", "عدد 30+ أداة",
                     "نسبة 50% هنا", "الرمز `C++` هنا", "السعر $5 هنا", "البريد a@b.com هنا", "انظر https://x.com/c++ هنا",
                     "الموقع GitHub.", "النطاق example.com هنا", "المعادلة $a+$ هنا", "من الواجهة/API هنا", "العنوان `a`/path هنا", "انتهت الجملة.GitHub هنا", "مشروع-X هنا", "إما Windows أو Linux/macOS هنا", "كلمة&#x2066;C++&#x2069; هنا"):
            self.assertEqual(hits(fine), [], fine)
        self.assertEqual(rules("Written in C++ and .NET", outside=True), [])
        self.assertIn((1, "term-edge-rtl"), rules("مكتوب بلغة C++ هنا"))                        # outside the div too: dir="auto"

    def test_language_names(self):
        """A line of links to translations is not Arabic text."""
        for md in ("**English** · [العربية](README.ar.md) · [فارسی](README.fa.md)", "- [English](README.md)\n- [العربية](README.ar.md)",
                   '<div align="center">\n\n**English** · [العربية](README.ar.md)\n\n</div>',
                   '<p align="center"><a href="a">English</a> | <a href="b">العربية</a> | <a href="c">اردو</a></p>'):
            self.assertEqual(rules(md + "\n\n<picture><img src='a.png' alt='x'></picture>", outside=True), [], md)
        self.assertEqual(rules("## العربية", outside=True), [(1, "outside-rtl-div")])          # a heading of the Arabic section
        self.assertEqual(rules("اقرأ العربية هنا", outside=True), [(1, "outside-rtl-div")])

    def test_two_arabic_words_in_the_div(self):
        line = "- Node.js / npm / Yarn / pnpm أو أحدث"
        self.assertEqual(rules('<div dir="rtl">\n\n' + line + "\n\n</div>"), [(3, "starts-ltr")])
        self.assertEqual(rules(line, outside=True), [])

    def test_markdown_in_html(self):
        hit = (4, "markdown-in-html")
        for under in ("## Title", "> [!NOTE]", "```sh\nls\n```", "- item", "see [x](y)", "| a | b |"):
            self.assertIn(hit, rules("<div>\n\n</div>\n" + under), under)
            self.assertNotIn("markdown-in-html", [r for _, r in rules("<div>\n\ntext\n</div>\n\n" + under)], under)
        self.assertIn((1, "markdown-in-html"), rules('<div dir="rtl"> نص **عريض**</div>'))
        self.assertEqual(rules('> [!NOTE]\n> <p dir="rtl"><b>نص</b></p>\n\n- x'), [])
        self.assertEqual(rules("<td><pre>\n# comment\n</pre></td>"), [])
        self.assertEqual(rules("```html\n</div>\n## x\n```"), [])
        self.assertEqual(rules('<div dir="rtl">\n**نص**\n</div>'), [(1, "div-blank-line")])   # reported once

    def test_words(self):
        words = load_words(GLOSSARY)

        def hits(md):
            return [(n, m.split("»")[0][1:]) for _, n, _, _, m in check_words("t.md", md.split("\n"), words)]
        self.assertEqual(hits("اكتب الكود هنا"), [(1, "الكود")])
        self.assertEqual(hits("نص\nثم بالكُود وللكود"), [(2, "الكود")])                 # prefixes, vowel marks, one per line
        self.assertEqual(hits("## التنصيب"), [(1, "التنصيب")])
        for fine in ("اكتب الشيفرة هنا", "«الكود» كلمة أخرى", "`الكود`", "[رابط](الكود.md)", "```\nالكود\n```",
                     "<!-- check-arabic: off -->\nالكود\n<!-- check-arabic: on -->", "الأكواب",
                     "الحفظ في مجلد", "طلب السحب"):
            self.assertEqual(hits(fine), [], fine)
        self.assertFalse({"الترقيع", "الحفظ"} & {w for _, w, _, _ in words})      # not marked replaced; everyday word

    def test_words_do_not_fail(self):
        with tempfile.TemporaryDirectory(dir=pathlib.Path(__file__).parent) as d:
            f = pathlib.Path(d, "x.md")
            f.write_text('<div dir="rtl">\n\nاكتب الكود هنا\n\n</div>\n', encoding="utf-8")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(main(["--words", "--github", "--no-info", str(f)]), 0)
                self.assertEqual(main([str(f)]), 0)
        self.assertEqual(out.getvalue().count("WORD glossary-word"), 1)
        self.assertIn("::notice file=", out.getvalue())

    def run_main(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = main(list(args))
        return code, out.getvalue(), err.getvalue().strip()

    def test_last_line(self):
        with tempfile.TemporaryDirectory(dir=pathlib.Path(__file__).parent) as d:
            self.assertEqual(self.run_main(d), (0, "", f"no .md files in {d}"))
            pathlib.Path(d, "a.md").write_text("English.\n", encoding="utf-8")
            self.assertEqual(self.run_main(d), (0, "", "1 file checked: no problems"))
            pathlib.Path(d, "b.md").write_text("نص عربي\n\n> اقتباس\n", encoding="utf-8")
            self.assertEqual(self.run_main(f"{d}/*.md")[::2], (1, "2 files checked: 2 warnings (--fix repairs most of them)"))
            pathlib.Path(d, "b.md").write_text('<div dir="rtl">\n\n> اقتباس\n\n</div>\n', encoding="utf-8")
            self.assertEqual(self.run_main(f"{d}/b.md")[2], "1 file checked: 1 warning")               # not one for --fix
            code, out, err = self.run_main("--github", f"{d}/none.md")
            self.assertEqual((code, out.startswith("::error file=")), (1, True))
            self.assertTrue(err.endswith("1 file checked: 1 error"))
            with self.assertRaises(SystemExit):
                self.run_main("--words", "--glossary", f"{d}/none.md", f"{d}/a.md")

    def test_github_command(self):
        self.assertEqual(github_command("a,b/x.md", 3, "WARN", "quote", "50% of\nit: x"),
                         "::warning file=a%2Cb/x.md,line=3,title=quote::50%25 of%0Ait: x")
        self.assertTrue(github_command("x.md", 1, "ERROR", "r", "m").startswith("::error file=x.md,line=1,"))

    def test_pictures(self):
        def hits(md):
            return [r for _, r in rules('<div dir="rtl">\n\n' + md + "\n\n</div>")]
        self.assertEqual(hits('<img src="a.svg">'), ["picture-no-alt"])
        self.assertEqual(hits("![](a.svg)"), ["picture-no-alt"])
        self.assertEqual(hits('<img src="a.svg" alt="">'), [])
        self.assertEqual(hits("![الترخيص](https://img.shields.io/badge/الترخيص-MIT-blue)"), ["shields-arabic"])
        self.assertEqual(hits("![x](https://img.shields.io/badge/%D8%A7%D9%84-MIT-blue)"), ["shields-arabic"])
        self.assertEqual(hits("![الترخيص](https://img.shields.io/badge/license-MIT-blue)"), [])

    def test_elements(self):
        self.assertIn((1, "quote"), rules("> اقتباس عربي"))
        self.assertIn((1, "task-list"), rules("- [ ] مهمة"))
        self.assertIn((1, "footnote"), rules("جملة.[^1]"))
        self.assertIn((1, "table-outside-rtl-div"), rules("| الاسم | الوصف |"))
        self.assertNotIn((3, "table-outside-rtl-div"), rules('<div dir="rtl">\n\n| الاسم | الوصف |\n\n</div>'))
        self.assertIn((1, "italic"), rules("هذا *نص مائل* هنا"))
        self.assertIn((1, "italic"), rules("هذا <i>مائل</i>"))
        self.assertNotIn((1, "italic"), rules("هذا **عريض** هنا"))
        self.assertIn((1, "stripped-tag"), rules("<u>نص</u>"))
        self.assertEqual(rules("```\nGitHub هو\n```"), [])        # code is skipped


    def test_once_per_stretch(self):
        """One div fixes a whole stretch, so it is one finding; so is a table."""
        def hits(md):
            return [(n, r) for _, n, _, r, _ in check_text("t.md", md.split("\n"))]
        self.assertEqual(hits("نص أول\n\n## عنوان\n\n![x](a.png)\n\n- بند\n- Item\n- بند"), [(1, "outside-rtl-div")])
        self.assertIn("(lines 1 to 3)", check_text("t.md", ["نص أول", "", "نص ثان"])[0][4])
        self.assertEqual(hits("نص أول\n\nAn English paragraph.\n\nنص ثان"), [(1, "outside-rtl-div"), (5, "outside-rtl-div")])
        self.assertEqual(hits("نص أول\n\n```sh\nls\n```\n\nنص ثان"), [(1, "outside-rtl-div"), (7, "outside-rtl-div")])
        self.assertEqual(hits("| ا | ب |\n|---|---|\n| ج | د |\n| هـ | و |"), [(1, "table-outside-rtl-div")])
        self.assertEqual(len(check_text("t.md", ["نص أول", "", "نص ثان"], every=True)), 2)

    def test_paragraph_tag_ends(self):
        """The browser closes an open <p> at the next block (GitHub's HTML, 2026-12-24)."""
        self.assertIn((3, "outside-rtl-div"), rules('<p dir="rtl">\n\nنص عربي\n\n</p>', outside=True))
        self.assertEqual(rules('<p dir="rtl">\n<b>نص</b>\n\n<p>\n<b>نص</b>', outside=True), [(5, "outside-rtl-div")])
        self.assertEqual(rules('<h1 dir="rtl">\n\nنص عربي\n\n</h1>', outside=True), [])          # a heading stays open

    def test_tags_over_lines(self):
        md = '<img src="a.png" width="9"\n  alt="لوحة تحكم\n  فيها > أرقام">\n\n<div\n  dir="rtl"\n>\n\nنص عربي\n\n</div>\n\nنص عربي'
        self.assertEqual(rules(md, outside=True), [(13, "outside-rtl-div")])
        self.assertEqual(rules("إذا كان x <y فالنص\nيبقى > كما هو", outside=True), [(1, "outside-rtl-div")])

    def test_left_to_right_on_purpose(self):
        self.assertEqual(rules('<p dir="ltr">\n<a href="a">English</a> ·\n<b>العربية</b>\n</p>', outside=True), [])
        self.assertEqual(rules('<div dir="rtl" align="right">\n\nنص عربي\n\n</div>', outside=True), [])   # dir is there
        self.assertEqual(rules("من عام ٢٠١٩ - ٢٠٢٥ فقط"), [])                     # Arabic digits read from the right


class Fix(unittest.TestCase):
    """--fix. Each case was seen in a real README; GitHub's rendering of 132 of them kept its content (2026-12-24)."""
    def fixed(self, md, want, left=()):
        new = fix_text(md.split("\n"))
        self.assertEqual("\n".join(new), want)
        self.assertEqual(fix_text(new), new)                                       # a second run changes nothing
        self.assertEqual([r for _, _, lv, r, _ in check_text("", new) if lv != "INFO"], list(left))

    def test_clean_file_stays(self):
        for md in ("", "English only.\n\n- a\n\n- b\n", '<div dir="rtl">\n\nنص عربي.\n\n</div>\n'):
            self.fixed(md, md)

    def test_lines(self):
        def one(line, want):
            self.fixed(f'<div dir="rtl">\n\n{line}\n\n</div>', f'<div dir="rtl">\n\n{want}\n\n</div>')
        one("GitHub هو الموقع.", "&rlm;GitHub هو الموقع.")
        one("- **GitHub** هو الموقع.", "- &rlm;**GitHub** هو الموقع.")
        one("## GitHub هو الموقع", "## &rlm;GitHub هو الموقع")
        one("- GitHub\n- بند عربي", "- &rlm;GitHub\n- بند عربي")
        one("استعمل `--x` و`a` و`&rlm;` هنا", "استعمل &lrm;`--x`&lrm; و`a` و&lrm;`&rlm;`&lrm; هنا")
        one("الوسم `v1-إصدار` هنا", "الوسم &#x2066;`v1-إصدار`&#x2069; هنا")
        one("اتصل على 050 123 4567 الآن", "اتصل على &#x2066;050 123 4567&#x2069; الآن")
        one("صدر في 2026-01-05 و`2026-01-06`", "صدر في &#x2066;2026-01-05&#x2069; و&#x2066;`2026-01-06`&#x2069;")
        one("[صدر 2026-01-05](https://x.com/2026-01-05)", "[صدر &#x2066;2026-01-05&#x2069;](https://x.com/2026-01-05)")
        one("العربية على GitHub · Arabic on GitHub now", "العربية على GitHub&rlm; · Arabic on GitHub now")
        one("- بند\n\n- بند", "- بند\n- بند")
        one("- بند\n\n- GitHub هو الموقع\n\n  - بند داخلي", "- بند\n- GitHub هو الموقع\n  - بند داخلي")
        one("لغة C++ و**C#** و[.NET](x) هنا", "لغة C++&lrm; و**C#&lrm;** و[&lrm;.NET](x) هنا")
        one("GitHub مكتوب بلغة C++", "&rlm;GitHub مكتوب بلغة C++&lrm;")
        one("يعمل على glibc 2.34+ (Fedora أو أحدث) الآن", "يعمل على glibc 2.34+&lrm; (Fedora أو أحدث) الآن")
        one("\U0001f1f5\U0001f1f8 صنع في فلسطين", "&rlm;\U0001f1f5\U0001f1f8 صنع في فلسطين")
        one("المجلد ~/.a ثم ~/b هنا", "المجلد &lrm;\\~/.a ثم &lrm;\\~/b هنا")                     # else ~ strikes the text out
        one("- [قالب](a%20(55%20x).json) 050 123 4567", "- [قالب](a%20(55%20x).json) &#x2066;050 123 4567&#x2069;")
        one("![أ](1.svg) ![ب](2.svg)", "&rlm;![أ](1.svg) ![ب](2.svg)")

    def test_attributes(self):
        self.fixed('<h1 align="center">مشروعي على GitHub</h1>', '<h1 align="center" dir="rtl">مشروعي على GitHub</h1>')
        self.fixed('<p align="right">نص عربي</p>', '<p dir="rtl">نص عربي</p>')
        self.fixed("<div align='right'>\n\nنص عربي\n\n</div>", '<div dir="rtl">\n\nنص عربي\n\n</div>')
        self.fixed("<details>\n<summary>التفاصيل</summary>\n\nText.\n\n</details>",
                   '<details>\n<summary dir="rtl">التفاصيل</summary>\n\nText.\n\n</details>')

    def test_div_around(self):
        self.fixed("# My project\n\n## نبذة\n\nنص عربي.\n- بند\n\n## About\n\nText.\n",
                   '# My project\n\n<div dir="rtl">\n\n## نبذة\n\nنص عربي.\n- بند\n\n</div>\n\n## About\n\nText.\n')
        self.fixed("نص عربي:\n```sh\nls\n```\nنص عربي", '<div dir="rtl">\n\nنص عربي:\n\n</div>\n\n```sh\nls\n```\n\n'
                   '<div dir="rtl">\n\nنص عربي\n\n</div>')
        self.fixed("<details>\n\nنص عربي\n</details>", '<details>\n\n<div dir="rtl">\n\nنص عربي\n\n</div>\n\n</details>')

    def test_code_leaves_the_div(self):
        self.fixed('<div dir="rtl">\n\nنص\n\n```sh\na\n```\n\n```sh\nb\n```\n\nنص\n\n</div>',
                   '<div dir="rtl">\n\nنص\n\n</div>\n\n```sh\na\n```\n\n```sh\nb\n```\n\n<div dir="rtl">\n\nنص\n\n</div>')
        self.fixed('<div dir="rtl">\n\n```sh\na\n```\n\n</div>\n', "```sh\na\n```\n")          # nothing else was in it
        self.fixed('<div dir="rtl" align="justify">\n\nنص\n\n> [!NOTE]\n> Text.\n\nنص\n\n</div>',
                   '<div dir="rtl" align="justify">\n\nنص\n\n</div>\n\n> [!NOTE]\n> Text.\n\n'
                   '<div dir="rtl" align="justify">\n\nنص\n\n</div>')

    def test_code_in_a_list(self):
        """The list ends before the code and goes on after it: indented code outside its list would show its backticks."""
        self.fixed("1. خطوة:\n\n   ```sh\n   ls\n     -l\n   ```\n\n   شرح الخطوة.\n\n2. خطوة",
                   '<div dir="rtl">\n\n1. خطوة:\n\n</div>\n\n```sh\nls\n  -l\n```\n\n'
                   '<div dir="rtl">\n\nشرح الخطوة.\n\n2. خطوة\n\n</div>')
        self.fixed('<div dir="rtl">\n\n1. خطوة:\n   ```sh\n   ls\n   ```\n   شرح الخطوة.\n2. خطوة\n\n</div>',
                   '<div dir="rtl">\n\n1. خطوة:\n\n</div>\n\n```sh\nls\n```\n\n'
                   '<div dir="rtl">\n\nشرح الخطوة.\n\n2. خطوة\n\n</div>')                      # 2. right under text is not a list
        self.fixed("- بند\n    - فرع:\n        ```sh\n        ls\n        ```\n    - فرع ثان",
                   '<div dir="rtl">\n\n- بند\n    - فرع:\n\n</div>\n\n```sh\nls\n```\n\n<div dir="rtl">\n\n- فرع ثان\n\n</div>')

    def test_alert_text(self):
        self.fixed("> [!NOTE]\n> ملاحظة **مهمة**.", '> [!NOTE]\n> <div dir="rtl">\n>\n> ملاحظة **مهمة**.\n>\n> </div>')
        self.fixed("> [!NOTE]\n> ملاحظة عربية.\n>\n> An English paragraph.", "> [!NOTE]\n> ملاحظة عربية.\n>\n> An English paragraph.",
                   ["alert-arabic-phone"])                                         # someone has to split it

    def test_left_for_you(self):
        for md, rule in (("> اقتباس عربي", "quote"), ("هذا *مائل* هنا", "italic"), ("- [ ] مهمة", "task-list"), ("جملة.[^1]", "footnote")):
            new = fix_text(['<div dir="rtl">', "", md, "", "</div>"])
            self.assertEqual(new[2], md)
            self.assertIn(rule, [r for _, _, _, r, _ in check_text("", new)])

    def test_muted_lines_stay(self):
        md = "<!-- check-arabic: off -->\nGitHub هو الموقع.\n<!-- check-arabic: on -->"
        self.fixed(md, md)

    def test_file_in_place(self):
        with tempfile.TemporaryDirectory(dir=pathlib.Path(__file__).parent) as d:
            f = pathlib.Path(d, "x.md")
            f.write_bytes(b"\xef\xbb\xbf" + "نص عربي\r\n\r\n> اقتباس\r\n".encode("utf-8"))
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(main(["--fix", str(f)]), 1)                         # the quote is left
            self.assertEqual(f.read_bytes(), b"\xef\xbb\xbf" + ('<div dir="rtl">\r\n\r\nنص عربي\r\n\r\n> اقتباس\r\n\r\n</div>\r\n').encode("utf-8"))
            self.assertIn("1 left for you", out.getvalue())


class TextTool(unittest.TestCase):
    def test_about(self):
        text, notes = arabic_text.about("دليل العربية", "Arabic guide.")
        self.assertEqual(text, "\u2067دليل العربية\u200f \u00b7 Arabic\u00a0guide.\u200e\u2069")
        self.assertEqual(notes, [])
        text, _ = arabic_text.about("دليل", "A tested guide to writing Arabic on GitHub, with tools.")
        joined = arabic_text.NBSP.join("A tested guide to writing Arabic".split(" "))
        self.assertIn(joined + " on GitHub, with tools.", text)
        _, notes = arabic_text.about("دليل " * 10, "x")
        self.assertTrue(notes)
        with self.assertRaises(ValueError):
            arabic_text.about("سطر\nثان", "x")

    def test_commit(self):
        msg = "README: تحديث القسم العربي.\n\nEnglish line.\nسطر فيه GitHub في وسطه.\n"
        self.assertEqual(arabic_text.commit(msg),
                         "\u2067README: تحديث القسم العربي.\u2069\n\nEnglish line.\n\u2067سطر فيه GitHub في وسطه.\u2069\n")
        self.assertEqual(arabic_text.commit("إضافة الاختبار على GitHub · Add test\n"),
                         "\u2067إضافة الاختبار على GitHub\u200f · Add test\u200e\u2069\n")

    def test_symbols(self):
        """C++ keeps its symbol in a title, the About text and a commit message too (T52)."""
        self.assertEqual(arabic_text.title("دعم C++ في الأداة"), "\u2067دعم C++\u200e في الأداة\u2069")
        self.assertEqual(arabic_text.title("مبني على .NET 8"), "\u2067مبني على \u200e.NET 8\u2069")
        self.assertEqual(arabic_text.title("العربية في C++ · Arabic in C++"),
                         "\u2067العربية في C++\u200e\u200f · Arabic in C++\u200e\u2069")                      # one mark at the end
        self.assertEqual(arabic_text.title("أداة · .NET tool"), "\u2067أداة\u200f · \u200e.NET tool\u200e\u2069")
        self.assertEqual(arabic_text.title(arabic_text.title("دعم C++ هنا")), arabic_text.title("دعم C++ هنا"))      # not doubled
        self.assertIn("C++\u200e", arabic_text.about("أداة للغة C++", "A tool for C++.")[0])
        self.assertEqual(arabic_text.commit("Fix C++ parser\n"), "Fix C++ parser\n")                            # English stays

    def test_text_review_fixes(self):
        self.assertEqual(arabic_text.title("Fix README."), "Fix README.")            # English titles left alone
        self.assertEqual(arabic_text.title("الإصدار 1.2.0 · Release 1.2.0"),
                         "\u2067الإصدار 1.2.0\u200f · Release 1.2.0\u200e\u2069")
        msg = "تحديث الدليل.\n\n  سطر مزاح فيه GitHub.\n\nSigned-off-by: عبد الله <a@b.c>\n"
        out = arabic_text.commit(msg).split("\n")
        self.assertTrue(out[2].startswith("  \u2067"))                                # indentation kept
        self.assertEqual(out[4], "Signed-off-by: عبد الله <a@b.c>")                  # trailer untouched
        with self.assertRaises(ValueError):
            arabic_text.about("", "English")
        with self.assertRaises(ValueError):
            arabic_text.about("سطر\u2028ثان", "x")
        _, notes = arabic_text.about("دليل", "x " * 200)
        self.assertTrue(any("350" in n for n in notes))
        text, _ = arabic_text.about("دليل", "Two  spaces here")
        self.assertNotIn(arabic_text.NBSP + arabic_text.NBSP, text)

    def test_text_review2_fixes(self):
        self.assertTrue(arabic_text.title("Follow-up: الجدول لا يظهر").startswith("\u2067"))
        self.assertTrue(arabic_text.commit("Re-do: إعادة الجدول.\n").startswith("\u2067"))      # subject, not a trailer
        msg = "عنوان.\n\nنص.\nSigned-off-by: عبد الله <a@b.c>\n"
        self.assertIn("\nSigned-off-by: عبد الله <a@b.c>\n", arabic_text.commit(msg))
        import os, tempfile, contextlib, io
        base = pathlib.Path(__file__).parent.parent / ".tmp"                      # scratch stays in the project
        base.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=base) as d:
            src, out = os.path.join(d, "m.txt"), os.path.join(d, "o.txt")
            with open(src, "w", encoding="utf-8-sig") as f:                    # a BOM, as PowerShell 5.1 writes
                f.write("عنوان الإيداع.\n")
            self.assertEqual(arabic_text.main(["commit", src, "--out", out]), 0)
            with open(out, encoding="utf-8") as f:
                self.assertEqual(f.read(), "\u2067عنوان الإيداع.\u2069\n")
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(arabic_text.main(["commit", os.path.join(d, "missing.txt")]), 2)
        _, notes = arabic_text.about("guide", "دليل")
        self.assertEqual(len(notes), 2)                                              # both parts swapped

    def test_text_review3_fixes(self):
        # blank lines at the end of the message do not hide the trailers
        msg = "عنوان.\n\nنص.\n\nSigned-off-by: عبد الله <a@b.c>\n\n"
        self.assertEqual(arabic_text.commit(msg).split("\n")[4], "Signed-off-by: عبد الله <a@b.c>")
        # an Arabic part with its own separator: the whole title is wrapped, the separator stays in the Arabic part
        self.assertEqual(arabic_text.title("الإصدار 1.2 · إصلاحات · Release 1.2 · Fixes"),
                         "\u2067الإصدار 1.2 · إصلاحات\u200f · Release 1.2 · Fixes\u200e\u2069")

    def test_title_no_double_marks(self):
        t = arabic_text.title("\u2067README: الجدول\u2069")
        self.assertEqual(t, "\u2067README: الجدول\u2069")


class LatinSlash(unittest.TestCase):
    def test_slash_without_spaces_is_one_run(self):
        self.assertEqual([r for _, r in rules("نمط IEC/ISO في الرسم.")], [])
        self.assertEqual([r for _, r in rules("مشاهد Factory I/O هنا.")], [])
        self.assertIn("latin-across-separator", [r for _, r in rules('<h4 dir="rtl">دليل GitHub / Guide</h4>')])


class Muted(unittest.TestCase):
    def test_off_on(self):
        md = "\n".join(["GitHub هو الموقع.", "<!-- check-arabic: off -->", "GitHub هو الموقع.",
                         "<!-- check-arabic: on -->", "GitHub هو الموقع."])
        self.assertEqual([n for n, r in rules(md) if r == "starts-ltr"], [1, 5])

    def test_structure_still_read(self):
        # a div opened inside the muted part still counts after it
        md = "\n".join(["<!-- check-arabic: off -->", '<div dir="rtl">', "", "<!-- check-arabic: on -->",
                         "سطر عربي.", "", "</div>"])
        self.assertEqual(rules(md, outside=True), [])


class Pictures(unittest.TestCase):
    def num(self, svg, pattern):
        return [float(x) for x in re.findall(pattern, svg)]

    def test_typing_from_the_right(self):
        svg = typing_svg.build(["مرحبًا بك", "سطر <ثانٍ>"], width=600)
        self.assertIn("direction='rtl'", svg)
        self.assertIn("&lt;ثانٍ&gt;", svg)                                  # text is escaped
        first_x = self.num(svg, r"attributeName='x' values='([0-9.]+);")
        self.assertTrue(all(x > 300 for x in first_x))                      # the uncovering starts on the right
        once = typing_svg.build(["سطر", "آخر"], once=True)
        self.assertIn("fill='freeze'", once)
        self.assertEqual(once.count("<text"), 1)                            # --once keeps only the first line
        with self.assertRaises(ValueError):
            typing_svg.build(["سطر", " "])

    def test_typing_latin_line(self):
        svg = typing_svg.build(["مرحبًا بك", "Welcome!"], width=600)
        self.assertEqual(re.findall(r"direction='(\w+)'", svg), ["rtl", "ltr"])
        first_x = self.num(svg, r"attributeName='x' values='([0-9.]+);")
        self.assertTrue(first_x[0] > 300 > first_x[1])                      # Arabic from the right, English from the left

    def test_typing_without_animation(self):
        """What shows where the animation does not run: the first line whole, not an empty picture."""
        still = re.sub(r"<animate[^>]*/>", "", typing_svg.build(["أول", "ثان"], width=600))
        self.assertEqual(re.findall(r"<rect y='0' height='70' x='0' width='(\d+)'", still), ["600", "0"])
        self.assertIn("prefers-reduced-motion", still)

    def test_text_is_escaped(self):
        text = "it's <b> & \"x\""
        for svg in (typing_svg.build([text]), typing_svg.build([text], still=True), arabic_cards.badge(text, text),
                    arabic_cards.quote(text, text), arabic_cards.alert("tip", text), arabic_cards.stats({"stars": 1}, text),
                    arabic_cards.activity([("1", 1)], text), ornaments.svg(9, 9, text, [])):
            root = xml.dom.minidom.parseString(svg).documentElement            # an error here: a broken picture
            self.assertIn("it's", root.getAttribute("aria-label"))

    def test_save_makes_the_folder(self):
        with tempfile.TemporaryDirectory(dir=pathlib.Path(__file__).parent) as d:
            out = pathlib.Path(d, "docs", "assets", "x.svg")
            with contextlib.redirect_stdout(io.StringIO()):
                arabic_cards.main(["badge", "--label", "الترخيص", "--value", "MIT", "--font", "", "--out", str(out)])
                arabic_text.main(["title", "عنوان", "--out", str(pathlib.Path(d, "new", "t.txt"))])
            self.assertTrue(out.read_text(encoding="utf-8").startswith("<svg"))
            self.assertTrue(pathlib.Path(d, "new", "t.txt").exists())

    def test_font_errors(self):
        def answer(url):
            asked.append(url)
            if "googleapis" in url and ("wght" in url or "Nofont" in url):
                raise urllib.error.HTTPError(url, 400, "Bad Request", None, None)
            return b"src: url(https://f/x.woff2) format('woff2')" if "googleapis" in url else b"font"
        asked = []
        with unittest.mock.patch.object(typing_svg, "download", answer):
            self.assertIn("font-family:'Rakkas'", typing_svg.font_face("Rakkas", "نص", 600))   # it has no weight 600
            self.assertEqual(len(asked), 3)
            with self.assertRaisesRegex(ValueError, "no family named 'Nofont'"):
                typing_svg.font_face("Nofont", "نص")
        with unittest.mock.patch.object(typing_svg, "download", side_effect=urllib.error.URLError("offline")):
            with self.assertRaisesRegex(ValueError, "cannot get the font"):
                typing_svg.font_face("Amiri", "نص")

    def test_github_errors(self):
        def says(answer):
            return unittest.mock.patch("urllib.request.urlopen", return_value=io.BytesIO(answer))
        with unittest.mock.patch.dict("os.environ", GITHUB_TOKEN="x"):
            with says(b'{"data":{"user":null},"errors":[{"message":"Could not resolve to a User"}]}'):
                with self.assertRaisesRegex(ValueError, "Could not resolve to a User"):
                    arabic_cards.github_stats("nobody")
            with says(b'{"data":{"user":{"id":1}}}'):
                self.assertEqual(arabic_cards.github_user("q", "me"), {"id": 1})
        with self.assertRaisesRegex(ValueError, "no days"):
            arabic_cards.activity([], "نشاطي")

    def test_still(self):
        svg = typing_svg.build(["سطر أول", "سطر ثان"], width=500, height=60, still=True)
        self.assertNotIn("<animate", svg)
        self.assertIn("height='120'", svg)                                  # two lines, one under the other
        self.assertEqual(svg.count("<text"), 2)

    def test_controls_not_counted(self):
        self.assertEqual(typing_svg.CONTROLS.sub("", "\u2067نص\u2069"), "نص")

    def test_badge_label_on_the_right(self):
        svg = arabic_cards.badge("الترخيص", "MIT")
        xs = self.num(svg, r"<text x='([0-9.]+)'")
        self.assertGreater(xs[0], xs[1])                                    # label right of the value
        # right to left, C++ would show as ++C
        for value, way in (("C++", "ltr"), ("3.10+", "ltr"), ("8.0 فأحدث", "rtl"), ("مستقر", "rtl")):
            self.assertEqual(re.findall(r"direction='(\w+)'", arabic_cards.badge("الترخيص", value)), ["rtl", way], value)

    def test_alert_head_on_the_right(self):
        svg = arabic_cards.alert("note", "فائدة", width=400)
        bar = self.num(svg, r"<rect x='([0-9.]+)'")[0]
        icon = self.num(svg, r"translate\(([0-9.]+) ")[0]
        title = self.num(svg, r"<text x='([0-9.]+)'")[0]
        self.assertTrue(bar > icon > title)                                # bar, then icon, then title, right to left
        self.assertIn(">فائدة<", svg)
        self.assertIn("direction='rtl'", svg)
        self.assertEqual(set(arabic_cards.ALERTS), {"note", "tip", "important", "warning", "caution"})

    def test_activity_from_the_right(self):
        svg = arabic_cards.activity([("1", 2), ("2", 0), ("3", 9)], "نشاطي", width=400)
        days = re.findall(r"<text x='([0-9.]+)' y='[0-9.]+' font-size='11' text-anchor='middle'>(\d+)<", svg)
        x = {label: float(v) for v, label in days}
        self.assertTrue(x["1"] > x["2"] > x["3"])                         # oldest day on the right
        nums = self.num(svg, r"<text x='([0-9.]+)' y='[0-9.]+' font-size='11' dominant-baseline")
        self.assertTrue(all(v > x["1"] for v in nums))                     # number axis right of the plot
        self.assertIn(">الأيام<", svg)
        self.assertIn(">المساهمات<", svg)

    def test_quote_and_stats(self):
        q = arabic_cards.quote("من جدّ وجد", "مثل عربي")
        self.assertIn("«من جدّ وجد»", q)
        self.assertIn("— مثل عربي", q)
        s = arabic_cards.stats({"stars": 84000, "commits": 38}, "إحصاءات")
        self.assertIn(">84k<", s)
        self.assertIn("مجموع النجوم", s)
        self.assertNotIn("المشكلات", s)                                     # only the numbers given
        self.assertEqual(arabic_cards.fmt_num(1234), "1.2k")
        self.assertEqual(arabic_cards.fmt_num(999), "999")
        self.assertEqual([arabic_cards.fmt_num(n) for n in (1000, 99960, 999949, 999950, 1234567)],
                         ["1k", "100k", "999.9k", "1M", "1.2M"])

    def test_ornaments(self):
        for svg in (ornaments.shamsa("#C9A24D", "#2B6A8F"), ornaments.interlace("#C9A24D", "#2B6A8F"),
                    ornaments.arabesque("#C9A24D", "#2B6A8F"), ornaments.arcade("#C9A24D", "#2B6A8F")):
            self.assertTrue(svg.startswith("<svg xmlns='http://www.w3.org/2000/svg' viewBox="))
            self.assertIn("<title>", svg)
        self.assertIn("scale(-1 1)", ornaments.arabesque("#C9A24D", "#2B6A8F"))   # mirrored halves


if __name__ == "__main__":
    unittest.main(verbosity=1)
