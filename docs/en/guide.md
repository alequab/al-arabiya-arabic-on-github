# Writing Arabic on GitHub: the guide

[العربية](../ar/guide.md) · [Test page (evidence)](../../tests/lab.md) · [Rules for AI tools](../../AGENTS.md) · [README styles](styles.md) · [Heritage style](heritage.md)

Every rule here was tested on github.com (November and December 2026). Phone-app (Android) results come from real screenshots
where the test says so, otherwise from `code/page_audit.js`, which copies the app. Most rules link to their test
(`T1`…`T54`) on the [test page](../../tests/lab.md). GitHub can change; if a rule stops working, open an issue.

## Contents

<details>
<summary>Show the ten sections</summary>

1. [How GitHub decides the direction](#1-how-github-decides-the-direction)
2. [Invisible marks you will need](#2-invisible-marks-you-will-need)
3. [Paragraphs, lists and mixed words](#3-paragraphs-lists-and-mixed-words)
4. [The RTL div: when it helps and when it hurts](#4-the-rtl-div-when-it-helps-and-when-it-hurts)
5. [Elements: what works and what to avoid](#5-elements-what-works-and-what-to-avoid)
6. [Styles, sizes, colour and fonts](#6-styles-sizes-colour-and-fonts)
7. [Fields outside Markdown: About, titles, labels, releases](#7-fields-outside-markdown-about-titles-labels-releases)
8. [Names: repo, topics, branches, tags, files](#8-names-repo-topics-branches-tags-files)
9. [The GitHub phone app](#9-the-github-phone-app)
10. [Checking your page](#10-checking-your-page)

</details>

## 1. How GitHub decides the direction

In Markdown files (README, `docs/*.md`), issue and PR bodies and comments, GitHub gives **every paragraph and heading
its own direction, taken from its first letter** (`dir="auto"`). An Arabic first letter makes the line
right to left; a Latin letter (also inside inline code or a link) or math makes it left to right. Numbers and most emoji
don't count: `2026 هو العام` stays right to left. Country flags and emoji made of letters (🇵🇸 🆕 ℹ️) count as Latin
letters. A list gets one direction for all its items, from the first letter in the list. ([T1](../../tests/lab.md#t1),
[T2](../../tests/lab.md#t2), [T49](../../tests/lab.md#t49), [T54](../../tests/lab.md#t54))

**The GitHub phone app does not do this.** It shows every paragraph left to right unless it is inside
`<div dir="rtl">`, and `&rlm;` does not help there. So wrap every Arabic section in the RTL div (seen on the
GitHub Android app; [T33](../../tests/lab.md#t33) shows each case).

Places that do **not** get this, and stay left to right:

| Place | What to do |
|---|---|
| The repo's About text | [Section 7](#about-text) |
| Issue, PR and release titles in lists | Wrap in RLI…PDI ([section 7](#titles-issues-prs-releases-labels)) |
| Release notes | Put the Arabic inside `<div dir="rtl">` ([section 7](#release-notes)) |
| Wiki pages, sidebar and footer | Put the Arabic inside `<div dir="rtl">`; `&rlm;` does not help. Page names: Arabic only, or the name in RLI…PDI ([T43](../../tests/lab.md#t43)) |
| `.txt` and code files | Shown as code, left to right: write Arabic docs in `.md` ([T28](../../tests/lab.md#t28)) |
| GitHub's own footnote list | Make footnotes by hand ([section 5](#footnotes)) |

## 2. Invisible marks you will need

| Mark | Code point | In Markdown | Use |
|---|---|---|---|
| RLM (right-to-left mark) | U+200F | `&rlm;` | Start of an Arabic line that opens with a Latin word, math or a country flag |
| LRM (left-to-right mark) | U+200E | `&lrm;` | Around code that starts or ends with a symbol, and beside the symbol of a plain term (`C++`, `.NET`). After the English in a one-line field, it keeps the full stop at its end |
| LRI (left-to-right isolate) | U+2066 | `&#x2066;` | Before numbers in groups, a date with hyphens, and code that mixes Arabic and Latin |
| RLI (right-to-left isolate) | U+2067 | (type the character) | Start of a one-line field: About, titles |
| PDI (pop directional isolate) | U+2069 | `&#x2069;` | End of either isolate |
| No-break space | U+00A0 | `&nbsp;` | Keeps two words on the same line |

Fields like the About text and titles take no HTML entities: the real characters must be in the text. The script
[`code/arabic_text.py`](../../code/arabic_text.py) builds them for you.

## 3. Paragraphs, lists and mixed words

- An Arabic line needs nothing: it sits on the right by itself. ([T1](../../tests/lab.md#t1))
- A line that **starts** with a Latin word (plain, in inline code or in a link) or inline math goes left to right, and
  its full stop and brackets jump. Start it with `&rlm;`. A number or most emoji at the start do no harm, but a country
  flag or an emoji made of letters (🆕, ℹ️) needs the mark too. ([T2](../../tests/lab.md#t2),
  [T3](../../tests/lab.md#t3), [T30](../../tests/lab.md#t30), [T54](../../tests/lab.md#t54))

  ```markdown
  &rlm;GitHub يأخذ اتجاه كل فقرة من أول حرف فيها.
  ```

- Math first: `&rlm;` **then a space**: `&rlm; $V = IR$ هي معادلة الجهد.` Without the space (`&rlm;$V`) the math is not
  drawn. ([T14](../../tests/lab.md#t14))
- Inline code that starts or ends with a symbol (`&rlm;`, `<div dir="rtl">`) inside an Arabic line: the symbol jumps to
  the other side. Put `&lrm;` before and after the code. Code that mixes Arabic and Latin letters: put `&#x2066;`
  before it and `&#x2069;` after it (a left-to-right isolate). The checker's rule `code-edge-rtl` finds both.
- The same happens to a Latin term that is not in code: `C++` shows as `++C`, `Python 3.10+` as `+Python 3.10`, `.NET` as
  `NET.` and `--help` as `help--`. Put `&lrm;` on the symbol's side: `C++&lrm;`, `Python 3.10+&lrm;`, `&lrm;.NET`. When
  more Latin text follows the symbol (`C++17`, `C++ API`), it stays in place. A number with its own sign (`30+`, `50%`)
  is fine as it is. The checker's rule `term-edge-rtl` finds these terms. ([T52](../../tests/lab.md#t52))
- Numbers in groups (a phone number `050 123 4567`, a time range `10:30 - 11:00`) inside an Arabic line show their
  groups in reverse order. Put `&#x2066;` before and `&#x2069;` after them. A single number (`2026`, `1.2.0`) is fine.
  A date or number with hyphens (`2026-01-05`) also reverses when the last letter before it is Arabic: it shows as
  `05-01-2026`. `05/01/2026` keeps its order. The checker's rules `digit-groups-rtl` and `hyphen-number-rtl` find both.
  Brackets around a Latin term (`(React 18)`) and a colon after one (`Gregorian:`) are fine on GitHub.
  ([T44](../../tests/lab.md#t44))
- Latin words **inside** an Arabic line are fine; a line ending with a Latin word and a full stop is fine too.
  ([T3](../../tests/lab.md#t3), [T11](../../tests/lab.md#t11))
- Bullet and numbered lists put their markers on the right by themselves. ([T4](../../tests/lab.md#t4),
  [T5](../../tests/lab.md#t5))
- Keep Arabic lists **tight**: no blank lines between items or inside an item. With a blank line GitHub wraps each item
  in its own paragraph, and the list turns left to right: bullets on the left, text on the right. If an item needs a
  second paragraph, start it with `<br>`. ([T34](../../tests/lab.md#t34), [T53](../../tests/lab.md#t53))
- A list takes its direction from its **first item** (GitHub sets `dir="auto"` on the whole list): if that item
  starts with a Latin word (also as the text of a link) or a bare address, every item runs left to right. Start it with
  Arabic or with `&rlm;`, and never reverse the words by hand to work around it. The items after it may start with a
  Latin word. ([T49](../../tests/lab.md#t49))
- In discussions and pull requests (bodies and comments) GitHub indents list items on the left only, so Arabic
  bullets hang at the right edge of the box. Wrap the list in `<dd>` … `</dd>`, with a blank line after the
  opening and before the closing tag. Keep it inside the `<div dir="rtl">`: without that div, `<dd>` indents the
  left side and the bullets stay on the edge. Files, issues and release notes indent the right side already: leave them.
  ([T48](../../tests/lab.md#t48))
- `<bdi>` and `<bdo>` (the HTML answer to mixed text) are removed by GitHub. ([T11](../../tests/lab.md#t11))
- `<p dir="rtl">` sets one paragraph right to left, also in the phone app. `align="right"` does not: it only moves
  the text, and the phone app scrambles its order. ([T33](../../tests/lab.md#t33))

### The writing itself

To translate a whole page, follow the [translation steps](translation.md).

The points below don't change how GitHub draws the page. They make the Arabic read well (adapted from the bilingual-copy skill of
[Dualkit](https://github.com/dualkit/dualkit), MIT License, Copyright (c) Sam Santos).
- Arabic punctuation: `،` `؛` `؟`. The full stop is the same in both languages.
- Modern Standard Arabic for docs and interface text.
- Headings, links and buttons as verbal nouns, which address no one by gender: «التثبيت», not «ثبّت». A set phrase such as
  «ابدأ من هنا» may stay.
- One digit system per page: Western (`2026`) or Arabic-Indic (`٢٠٢٦`), not both. The heritage style keeps
  Arabic-Indic for verse numbers, footnote marks and the Hijri date only.
- Names of products and tools stay in Latin letters (GitHub, React, npm); translate common words (ملف, مجلد, تثبيت).
  Each English term has one Arabic word: see the [glossary](../glossary.md#glossary) and the
  [hardware and AI glossary](../glossary-hardware.md#hardware-and-ai-glossary).

From [Microsoft's Arabic style guide](https://download.microsoft.com/download/5/6/d/56d1774f-ac3f-4ad9-80af-a6dfd5df419d/ara-sau-StyleGuide.pdf),
[Arabic Wikipedia's style guide](https://ar.wikipedia.org/wiki/ويكيبيديا:دليل_الأسلوب/اللغة) and the
[Aosus guide to translating open-source projects](https://discourse.aosus.org/t/topic/2912):
- Zero, one and two as words, not digits: «لا توجد مشكلات», «مشكلة واحدة», «مشكلتان». Digits from three up. (In
  running text this guide also writes small numbers as words: «ثلاثة مواضع».)
- A punctuation mark sticks to the word before it and has a space after it: «في العادة، يكون», not «في العادة ،يكون».
  An opening bracket has a space before it and none after; a closing one the other way round.
- No space in a percentage: `50%`, not `% 50`.
- An English word in a possessive goes after the Arabic: «الجداول البيانية لبرنامج Excel», not «جداول Excel البيانية».
- Don't hang two verbal nouns on one shared noun. Give the first its noun and the second a pronoun: «إنشاء التقارير
  وإرسالها», not «إنشاء وإرسال التقارير».
- Write the verb itself rather than قام with a verbal noun: «فتحتُ الملف», not «قمتُ بفتح الملف».
- The passive rather than تم + verbal noun, unless it means "was completed": «فُتح الملف», not «تم فتح الملف».
- Possessive pronouns only where needed: «ملفاتي», not «الملفات الخاصة بي»; not every "your" is translated.
- Vowel marks only where a word could be misread («قَبْل» and «قِبَل»), and none in titles: they break search.

From the [language tips in the Arabic translation of Pro Git](https://www.noureddin.dev/progit2/terms_general_tips.html),
in our own words and with our own examples:
- The noun comes first in "the same file": «الملف نفسه», not «نفس الملف».
- Don't start a result clause with «مما» ("which makes…"). To say "add the tag so the text shows correctly", write
  «أضف الوسم ليظهر النص صحيحًا», with a verb of purpose, and not a second clause with «مما».
- Prefer «يستعمل» for using tools and files, and «يستخدم» for something that gives a service, such as GitHub, though many
  writers treat the two as the same.
- To say "replace the old with the new", write «أبدل القديم بالجديد», not «استبدل القديم بالجديد»: after «استبدل» the ب
  marks the thing given up, so the meaning is reversed.
- For "still", write «ما زال» or «لا يزال», not «لا زال», which is for prayers (wishing that something lasts).
- A feature is «ميزة» (what the program does); an advantage is «مزيّة» (what makes it better than another).

We differ from these guides on purpose in three places:
- Quotation marks «» rather than "…" (Microsoft's choice): Arabic has them and their direction never gets confused.
- No tatweel «ـ» in place of a dash (Microsoft suggests it): search does not find a word that contains tatweel.
  ([T40](../../tests/lab.md#t40))
- Product names in Latin letters, where Wikipedia spells them in Arabic by sound («أيزو»): readers on GitHub search
  for them and type them in Latin letters.

## 4. The RTL div: when it helps and when it hurts

On the website `<div dir="rtl">` does not change paragraphs (they keep their own direction). Put it around every
Arabic section anyway, because:

- **The phone app needs it**: outside it, the app shows Arabic left to right. ([T33](../../tests/lab.md#t33))
- **Tables need it**: inside it the first column is on the right and the table sits on the right.
  `<table dir="rtl">` gets the column order right but leaves the table on the left. ([T6](../../tests/lab.md#t6))
- **Release notes need it** (they get no automatic direction).

But **close it** around:

- **Code blocks without a language** (or with the language `text`): inside the div they show right to left.
  ([T31](../../tests/lab.md#t31))
- **GitHub alerts** (`> [!NOTE]`): inside the div they are not drawn at all; the raw `[!NOTE]` text shows.
  ([T29](../../tests/lab.md#t29))

A code block **with** a language name (such as `powershell` or `markdown`) ignores the div: GitHub takes its
direction from its first letter. If that letter is Arabic the block shows right to left, so start it with a Latin
line, such as an English comment. ([T31](../../tests/lab.md#t31), [T10](../../tests/lab.md#t10)) That is the website
only: the phone app has no dir="auto", so there a code block inside the div shows right to left even with a
language. So close the div around every code block.

Leave a blank line after `<div dir="rtl">` **and after `</div>`**. Each tag starts an HTML block that lasts until the next
blank line, so a heading, list, alert or code block right under either tag shows as raw text. The blank line before
`</div>` is only for neatness. The checker's rule `markdown-in-html` finds these lines. ([T50](../../tests/lab.md#t50))

```markdown
<div dir="rtl">

## التثبيت

| الأداة | الأمر |
|---|---|
| الفحص | `python code/check_arabic_md.py` |

</div>

    ```powershell
    python code/check_arabic_md.py README.md
    ```

<div dir="rtl">

بقية القسم العربي.

</div>
```

**Numbered steps with a command under them** follow the same rule. A code block indented under its item stays inside the div,
and the blank line before it turns the whole list left to right. So close the div, write the code and open the div again,
all at the start of the line, then go on with the next number. GitHub keeps the number that you type.
([T53](../../tests/lab.md#t53))

````markdown
<div dir="rtl">

1. استنسخ المستودع:

</div>

```bash
git clone https://github.com/USER/REPO.git
```

<div dir="rtl">

2. افتح المجلد.

</div>
````

## 5. Elements: what works and what to avoid

| Element | On github.com | Note |
|---|---|---|
| Headings and links to them (`#البدء-السريع`) | ✔ also with vowel marks and English words | [T7](../../tests/lab.md#t7) |
| `<details>` / `<summary>` | ✔ arrow on the right | [T9](../../tests/lab.md#t9) |
| Task lists `- [ ]` | ✔ on the website, ✘ in the phone app (checkbox covers the words) | [T12](../../tests/lab.md#t12) |
| Quotes `>` | ✘ the bar stays on the left | [T12](../../tests/lab.md#t12) |
| GitHub alerts `> [!NOTE]` | ✔ outside the div, with the Arabic text in `<p dir="rtl">`; title always in English; ✘ inside the div | [T29](../../tests/lab.md#t29), [T35](../../tests/lab.md#t35) |
| Footnotes `[^1]` | ✘ the list at the bottom is left to right | [T16](../../tests/lab.md#t16) |
| Mermaid diagrams | ✔ Arabic labels; use `flowchart RL`; ✘ phone app | [T13](../../tests/lab.md#t13) |
| CSV files | ⚠ drawn as a left-to-right table (first column on the left); use a Markdown table in the RTL div | [T39](../../tests/lab.md#t39) |
| Jupyter notebooks | ✘ Markdown cells left to right, `dir="rtl"` ignored; keep Arabic notes in `.md` files | [T39](../../tests/lab.md#t39) |
| Math `$...$` | ✔ `\text{عربي}` works; ✘ phone app | [T14](../../tests/lab.md#t14) |
| Emoji at the start of a line | ✔ most of them; ✘ country flags and emoji made of letters (🆕, ℹ️): start the line with `&rlm;` | [T18](../../tests/lab.md#t18), [T54](../../tests/lab.md#t54) |
| `<kbd>` | ✔ | [T11](../../tests/lab.md#t11) |
| Vowel marks (tashkeel), kashida (ـ) | ✔ | [T15](../../tests/lab.md#t15), [T27](../../tests/lab.md#t27) |

### Footnotes

Make them by hand, inside the RTL div:

```markdown
<!-- hand-made footnote -->
جملة لها حاشية.<sup>[١](#حاشية-١)</sup>

**الحواشي**

<a name="حاشية-١"></a>١. نص الحاشية. [↩](#اسم-القسم)
```

### Alerts with Arabic text

An alert can't go inside the RTL div (it is not drawn there), so its Arabic text has no direction in the phone app.
Wrap the text in `<p dir="rtl">` (or a `<div dir="rtl">` inside the alert); the website draws both
([T35](../../tests/lab.md#t35)):

```markdown
> [!NOTE]
> <p dir="rtl">ملاحظة: النص العربي هنا.</p>
```

GitHub always writes the title in English ("Note"). For an Arabic title the only way is a picture that looks like the
head of the alert. Make it **one picture that reads on dark and light** (its own background, or a colour like GitHub
blue), shown with a plain `<img>`: the phone app does not load `<picture>` or the `#gh-dark-mode-only` trick
([T32](../../tests/lab.md#t32)). Put the text under it as real text in the RTL div, so it can be copied and searched. `code/arabic_cards.py alert` makes
it, with the bar, icon and title on the right ([heritage style](heritage.md#copy-paste-parts)):

```sh
python code/arabic_cards.py alert --kind note --title "ملاحظة" --out docs/assets/alerts/note.svg
```

```html
<img src="docs/assets/alerts/note.svg" alt="ملاحظة">
```

## 6. Styles, sizes, colour and fonts

| Style | Result | Test |
|---|---|---|
| Bold `**` / `<b>` | ✔ | [T19](../../tests/lab.md#t19) |
| Italic `*` / `<i>` | ✘ Arabic has no italic; the browser slants it. Avoid | [T20](../../tests/lab.md#t20) |
| Strikethrough `~~`, `<ins>` underline, `<mark>` highlight | ✔ | [T21](../../tests/lab.md#t21) |
| `<u>`, `<font>`, `<span style>` | ✘ removed | [T21](../../tests/lab.md#t21), [T25](../../tests/lab.md#t25) |
| `<sub>`, `<sup>` | ⚠ they shrink Arabic to 12px, where dots and vowel marks blur: use them only for footnote marks | [T22](../../tests/lab.md#t22), [T44](../../tests/lab.md#t44) |
| `<small>` | ✘ removed | [T44](../../tests/lab.md#t44) |
| Inline code / code blocks | Arabic shows thin and spaced out in the code font: keep Arabic out of code | [T23](../../tests/lab.md#t23) |
| Justified lines (both edges straight, like Word's Justify): `<div dir="rtl" align="justify">` | ✔ on the website; the browser widens the spaces, it doesn't stretch letters (kashida). Phone app not verified | [T36](../../tests/lab.md#t36) |

**Sizes**: `#` and `##` (and HTML `<h1>`, `<h2>`) get a line under them. `<h3>` is the biggest text without a
line; `<h5>` and `<h6>` are small and grey. ([T8](../../tests/lab.md#t8), [T22](../../tests/lab.md#t22))

**Colour**: only through math, `$\color{green}\text{نص}$`. It uses the math font, is small, and the phone app shows
the raw code. `\colorbox` and `\fcolorbox` are refused. ([T24](../../tests/lab.md#t24))

**Fonts**: GitHub uses the reader's system font. A chosen Arabic font is only possible as a picture: one plain
`<img>` in a colour that reads on dark and light (the phone app can't switch pictures by theme), with the text in the
alt text. [T26](../../tests/lab.md#t26) shows one heading in eight Windows fonts,
made by [`code/make-font-samples.ps1`](../../code/make-font-samples.ps1). [`code/typing_svg.py`](../../code/typing_svg.py)
builds a Google font into the picture and writes from the right; badges and cards come from
[`code/arabic_cards.py`](../../code/arabic_cards.py), manuscript ornaments from [`code/ornaments.py`](../../code/ornaments.py)
([styles](styles.md), [heritage](heritage.md)).

### Pictures with Arabic text

Screenshots, diagrams, and drawn text follow these rules. All of them come from [T51](../../tests/lab.md#t51).

- **Pictures in a row start from the left on the website**, even inside the RTL div: GitHub puts the row in a paragraph
  with `dir="auto"`, and a row with no letters counts as left to right. The phone app starts the same row from the right.
  Write the row as `<p dir="rtl">` with no blank line inside it, and the first picture is on the right. The checker's
  rule `picture-row-ltr` finds these rows:

```html
<p dir="rtl">
<img src="one.png" alt="الشاشة الأولى" width="200">
<img src="two.png" alt="الشاشة الثانية" width="200">
</p>
```

- **Captions**: put the pictures in the first row of a table and the captions in the second, inside the RTL div. For
  one picture, use `<p align="center" dir="rtl">` with the picture, `<br>`, and the caption. Avoid `<figure>`: GitHub
  removes it with its `dir`, and the full stop moves to the wrong side.
- **Text size**: a 1200px wide picture shrinks to about 380px on a phone. Text drawn at 14px or 24px is then too small
  to read, and 40px is readable. Draw text at 1/30 of the picture's width or more, or crop the screenshot.
- **Text in an SVG** needs `direction="rtl"` on each `<text>`. Without it, text placed at the right edge runs out of the
  picture.
- **Fonts in an SVG**: a font that is only named shows if the reader's device has it. Otherwise the reader sees another
  font. Build the font into the file (`code/typing_svg.py` does) or export a PNG.
- **Alt text** takes the direction of the text around it. If the picture fails to load outside the RTL div, a sentence
  that mixes Arabic and Latin words is shown in the wrong order. Keep Arabic pictures inside the div.
- **File names** in Arabic work on the website and in the app. Write a space in a name as `%20`.

## 7. Fields outside Markdown: About, titles, labels, releases

### About text

The About box is always left to right and lined up on the left, on the website and in the phone app. You can get the
order right, not the side.

- Build it as **one right-to-left piece**: `RLI` + Arabic + `RLM` + ` · ` + English + `LRM` + `PDI`, and join the
  first ~30 characters of the English with no-break spaces.
  - The Arabic is read first and keeps its Latin words, brackets and full stops in place.
  - `RLM` keeps the `·` with the Arabic. Without it, a Latin word that ends the Arabic part (`على GitHub`) joins the
    English and moves to the wrong side (seen in the phone app).
  - The joined start of the English is too long to squeeze in beside the Arabic, so the Arabic gets a line of its own
    and the English starts on the next line (measured at 272–420 px and 16–18 px text: the website's and a phone's).
  - `LRM` keeps the English full stop at the end of the English.
  - A term such as `C++` or `.NET` needs the `LRM` character beside its symbol here too, and in titles and commit
    messages ([T52](../../tests/lab.md#t52)). The script puts it there.
  - In one-line lists (your repositories page) the Arabic sits to the right of the English, where an Arabic reader
    starts.
- Keep the Arabic short enough for one line (about 35 letters). A second Arabic line starts on the left.
- Without any marks, keep the Arabic part free of Latin words and full stops.
- Refused or useless: a new line (API error), U+2028 (shows nothing), flag emoji (letters on Windows).

```powershell
python code/arabic_text.py about --ar "دليل كتابة العربية على GitHub" --en "Guide to writing Arabic on GitHub." --out about.txt
gh api -X PATCH repos/OWNER/REPO -F description=@about.txt
```

### Titles: issues, PRs, releases, labels

Shown left to right. An Arabic title with a Latin word, number or bracket gets scrambled
(in `README: الجدول لا يظهر من اليمين في الإصدار 2` the `README:` lands at the far left, where an Arabic
reader finishes). Wrap the title in RLI…PDI. Wrap a bilingual `Arabic · English` title whole, like the About text
(RLI + Arabic + RLM + ` · ` + English + LRM + PDI): issue and commit lists then show the Arabic on the right, read
first. With only the Arabic part wrapped, the Arabic lands on the left. ([T46](../../tests/lab.md#t46))

```powershell
python code/arabic_text.py title "README: الجدول لا يظهر من اليمين في الإصدار 2" --out title.txt
gh api repos/OWNER/REPO/issues -F title=@title.txt -F body=@body.md
```

Labels and milestones take Arabic.

### Commit messages

GitHub shows commit titles and bodies left to right, left-aligned, as plain text (the body in a code font): no
Markdown, no automatic direction, and `&rlm;` or an RLM at the start of a line does nothing. An Arabic-only line reads
right, but one with a Latin word, a number or a full stop gets scrambled. So wrap every Arabic line in RLI…PDI, and a
bilingual title whole, as above, so the commit list shows the Arabic on the right.
([T37](../../tests/lab.md#t37))

```powershell
python code/arabic_text.py commit message.txt --out commit.txt
git commit -F commit.txt
```

Pull request bodies and comments are Markdown, like files; the diff view shows Arabic left to right in the code
font. ([T38](../../tests/lab.md#t38))

### Discussions, polls and Gists

Discussion bodies, comments, answers and Gist Markdown files work like issue bodies. Discussion titles, category
names, poll questions and options, and Gist descriptions are left-to-right fields: wrap Arabic with a Latin word,
number or bracket in RLI…PDI, and a bilingual line whole, as for titles ([T46](../../tests/lab.md#t46)). A Gist is named after its first file alphabetically, and Arabic names
sort last. ([T41](../../tests/lab.md#t41), [T42](../../tests/lab.md#t42))

### Search

Search finds Arabic words in code, issues, pull requests, commit titles (default branch only) and wiki pages, but
matches letters exactly: a word written with
tatweel (المـــفتاح) or vowel marks (المِصْباح) is not found by its plain spelling, nor the other way round. Keep
both out of titles and words people will search for. ([T40](../../tests/lab.md#t40), [T43](../../tests/lab.md#t43))

### Release notes

Release notes get no automatic direction: without a div the Arabic list sits on the left with its full stops on the
wrong side. Put the Arabic part in the RTL div:

```markdown
<div dir="rtl">

## ما الجديد

- &rlm;AGENTS.md فيه القواعد لأدوات الذكاء الاصطناعي.

</div>

---

## What's new

- AGENTS.md has the rules for AI tools.
```

## 8. Names: repo, topics, branches, tags, files

| Name | Arabic? | What happens |
|---|---|---|
| Repo name | ✘ | Arabic letters become `-` (`مختبر-عربي-lab` became `----lab`) |
| Topics | ✘ | Refused |
| Labels, milestones | ✔ | Fine |
| Branches | works | Small code font, `%D8%...` in links, hard to type in a terminal |
| File and folder names | works | `%D8%...` links; `.md` sits on the wrong side in lists |
| Tags | works, with care | See below |

Tags, tested with a release each:

| Tag | On the Tags page | "Source code (zip)" file | Version tools (semver) |
|---|---|---|---|
| `v1.2.0` | fine | `repo-1.2.0.zip` | ✔ |
| `إصدار-1.2.0` | Arabic on the right, number on the left | `repo--1.2.0.zip` | ✘ (a loose search finds 1.2.0) |
| `v1.2.0-إصدار` | number left, Arabic right | `repo-1.2.0-.zip` | ✘ |
| `إصدار-١.٢.٠` | fine | `repo--.-.-.zip` (version lost) | ✘ |

- If you want Arabic tags: Arabic word + Western digits, `إصدار-1.2.0`. Never Arabic-Indic digits.
- If something reads the tag as a version (an app updater, a version script, semver sorting): keep `vX.Y.Z` and put
  the Arabic in the release title.

## 9. The GitHub phone app

The Android app draws less than the website (checked on this repo, November 2026):

| Thing | In the app |
|---|---|
| Math | Not drawn: raw `$...$` code shows |
| Mermaid | Not drawn: the code shows |
| Task lists in Arabic | The checkbox sits on top of the words |
| Arabic outside `<div dir="rtl">` | Left to right; `&rlm;` does not help ([T33](../../tests/lab.md#t33)) |
| `<picture>` and `#gh-dark-mode-only` pictures | Not loaded: broken icon plus the alt text. Only a plain `<img>` loads, so a dark/light pair is impossible: use one picture that reads on both ([T32](../../tests/lab.md#t32)) |
| `align="right"` | Text moves right but stays left to right, so its order is scrambled. Use `dir="rtl"` ([T33](../../tests/lab.md#t33)) |
| `<p dir="rtl">` | Works, for one paragraph ([T33](../../tests/lab.md#t33)) |
| Arabic in a GitHub alert | Left to right unless wrapped in `<p dir="rtl">` ([T29](../../tests/lab.md#t29), [T35](../../tests/lab.md#t35)) |
| A centered line mixing Arabic and English | Order scrambled: give the element `dir="rtl"`, e.g. `<h4 dir="rtl">`. If the Arabic part ends with a Latin word, put `&rlm;` after it: `العربية على GitHub&rlm; · Arabic on GitHub` |
| GitHub's footnote list, loose lists | Footnotes left to right (avoid them); loose lists are fine in the app |
| Arabic inside the RTL div, lists, release titles | Fine |

So: wrap all Arabic in the RTL div (or `<p dir="rtl">`), use one plain `<img>` per picture that reads on dark and
light, always put the full text in a picture's alt text, give important diagrams a picture
too, and keep math and task lists out of Arabic text that must read well on a phone. The app also keeps an old copy
of a page for a while: pull down to refresh before judging a change.

## 10. Checking your page

1. Run the checker on your Markdown files:

   ```powershell
   python code/check_arabic_md.py PATH/TO/README.md
   ```

   It prints the line, the rule and the remedy for each problem, then the number of errors and warnings. With `--fix` it
   repairs most of them in the file itself, then prints what is left for you, such as quotes, italic and task lists. This
   option changes the file, so commit your work first, then read the changes with `git diff`:

   ```powershell
   python code/check_arabic_md.py --fix PATH/TO/README.md
   ```

   Put a deliberate mistake (a "before" example) between `<!-- check-arabic: off -->` and
   `<!-- check-arabic: on -->`: the checker still reads it but does not report it.

   With `--words` it also advises on Arabic words that the [glossary](../glossary.md#glossary) replaced.

   To run it on every pull request in your repo, use the [GitHub Action](../../README.md#check-every-pull-request).

2. Render with GitHub's API before pushing (catches alerts that did not render):

   ```powershell
   gh api -X POST markdown -f mode=gfm -F text=@README.md
   ```

3. After pushing, open the page on github.com, paste [`code/page_audit.js`](../../code/page_audit.js) into the browser
   console (F12) and run `auditArabic("web")`, then `auditArabic("phone")`. If Chrome or Edge refuses the paste, type
   `allow pasting`, press Enter, then paste again. It lists every Arabic block that runs left to right, every list with its
   bullets on the left, picture rows and hyphenated dates in reverse order, every symbol on the wrong side of its Latin
   word, and every picture, math, diagram or alert that won't show. The phone mode copies the GitHub Android app (it
   matched real phone screenshots).
4. Look at it in the GitHub phone app once by eye (pull down to refresh first).

---

Next: [README styles](styles.md)
