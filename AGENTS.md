# AGENTS.md: rules for AI tools writing Arabic on GitHub

Use these rules whenever you write Arabic (or any right-to-left text) for GitHub: README and other Markdown files,
issues, pull requests, comments, release notes, the repo About text, titles, labels and names. The files named here are in
https://github.com/alequab/al-arabiya-arabic-on-github. From another repo, read them at
`https://raw.githubusercontent.com/alequab/al-arabiya-arabic-on-github/main/` + the path. Each rule was tested on
github.com (2026-11 and 2026-12); phone-app (Android) results come from real screenshots where the lab says so, otherwise
from `code/page_audit.js`, which copies the app. Evidence: `tests/lab.md` (tests T1–T54). Full guide:
`docs/en/guide.md` (English), `docs/ar/guide.md` (Arabic).

## Characters

- RLM = U+200F (`&rlm;` in Markdown). LRM = U+200E (`&lrm;`). LRI = U+2066 (`&#x2066;`). RLI = U+2067. PDI = U+2069
  (`&#x2069;`). No-break space = U+00A0.
- Plain-text fields (About, titles, labels) take no HTML entities: insert the real characters.
- Write text containing these characters from a script into a UTF-8 file and pass the file
  (`gh api ... -F description=@file`, `gh api repos/OWNER/REPO/issues -F title=@title.txt -F body=@body.md`). Windows PowerShell 5.1 mangles them when typed or
  passed as arguments. `code/arabic_text.py` builds them.

## Markdown (README, docs, issue and PR bodies, comments)

1. GitHub sets `dir="auto"` on every paragraph, heading and list (on the `<ul>`/`<ol>`, not on each item): direction
   comes from the first strong letter.
   Arabic lines need nothing.
2. If an Arabic line starts with a Latin word (plain, in inline code or in link text), start it with `&rlm;`.
   Numbers and most emoji at the start do not matter. Country flags and emoji made of letters (🇵🇸 🆕 ℹ️) count as Latin
   letters (T54).
3. If an Arabic line starts with inline math, write `&rlm; ` (with a space) before the `$`. `&rlm;$` breaks the math.
4. Wrap every Arabic section in `<div dir="rtl">` … `</div>`, with a blank line after the opening tag
   and after the closing tag: Markdown right under either tag shows as raw text (T50). The GitHub phone app shows Arabic
   left to right without it (and ignores `&rlm;`); tables and release notes need it on the website too.
5. Close the div before every GitHub alert (`> [!NOTE]` etc.) and every code block, and reopen it after: alerts
   inside the div are not rendered, and code blocks without a language (or with `text`) turn right to left in it.
   A code block with any other language name takes its direction from its first letter (the div does not matter): if that
   letter is Arabic it shows right to left, so start it with a Latin line (an English comment). That is the website
   only: the phone app has no dir="auto", so there every code block inside the div shows right to left. So close the
   div around every code block, with or without a language. Under a numbered step, write `</div>`, the code and
   `<div dir="rtl">` at the start of the line, not indented under the item, then go on with the next number (T53).
6. Do not use in Arabic text: `>` quotes (bar stays left), `[^1]` footnotes (list renders left to right),
   italic (`*x*`, `<i>`, `<em>`), `<u>`, `<font>`, `<span style>`, `<bdi>`, `<bdo>` (stripped), task lists `- [ ]`
   (broken in the phone app).
   - **6a.** Keep Arabic lists tight (no blank lines between items or inside one): a loose list turns left to right, bullets on
     the left. A second paragraph in an item starts with `<br>` (T53).
   - **6c.** A list takes its direction from its first item: never start the first item of an Arabic list with a Latin
     word (also as the text of a link) or a bare address, or the whole list turns left to right. Start it with Arabic or
     `&rlm;` (T49). Later items may start with a Latin word. Never reverse the words by hand to work around it.
   - **6b.** Discussions and pull requests (bodies and comments) indent list items on the left only, so an Arabic
     list's bullets hang at the right edge of the box. Wrap the list in `<dd>` … `</dd>` with a blank line after the
     opening and before the closing tag, inside the RTL div of rule 4: without that div `<dd>` indents the left side and
     the bullets stay on the edge (T48). Not in files, issues or release notes: they indent the right side
     already, and `<dd>` doubles it.
7. Footnotes: by hand. `جملة.<sup>[١](#حاشية-١)</sup>` and, at the end of the section,
   `<a name="حاشية-١"></a>١. نص الحاشية.`
   - **7a.** Numbers in groups inside Arabic text (`050 123 4567`, `10:30 - 11:00`) reverse their groups: put `&#x2066;`
     before and `&#x2069;` after them (T44). A date or number with hyphens (`2026-01-05`) does the same after an Arabic word. `<small>` is removed; `<sub>`/`<sup>` make Arabic 12px (footnote marks only).
   - **7b.** Writing: Arabic punctuation (، ؛ ؟), Modern Standard Arabic, headings and buttons as verbal nouns (التثبيت, not
     ثبّت), one digit system per page (the heritage style keeps Arabic-Indic for verse numbers, footnote marks and the Hijri
     date), product names in Latin letters. For each English term use the Arabic word in `docs/glossary.md` (graphics processors, memory, AI models,
     tokens and agents: `docs/glossary-hardware.md`).
   - **7c.** Translating into Arabic: before you write, list the terms and take each Arabic word from the two glossaries.
     A term that is missing or marked ؟: say which word you chose and why, don't pass it off as the glossary's. Keep every
     condition, number, example and strength ("never" is not "avoid"). Afterwards run the checker with `--words`, then have a
     fresh reader compare the two texts with the prompt in `docs/en/translation.md`, and check its findings yourself.
8. Keep Arabic out of code spans and code blocks (the monospace font renders it thin and spaced).
   - **8a.** In Arabic text,
     inline code that starts or ends with a symbol (`&rlm;`, `<br>`, `[^1]`) gets `&lrm;` before and after it; code mixing
     Arabic and Latin letters gets `&#x2066;` before and `&#x2069;` after. Attribute text (`align="left"`) always in code.
   - **8b.** A Latin term with a symbol at its edge, outside code (`C++`, `C#`, `Python 3.10+`, `.NET`, `--help`), gets `&lrm;`
     on the symbol's side (`C++&lrm;`, `&lrm;.NET`), also in table cells, or it shows as `++C` and `NET.` (T52). In titles, the
     About text and commit messages it is the real character U+200E: `code/arabic_text.py` puts it there.
9. For bigger text without a rule line use `<h3>`; `#`, `##`, `<h1>`, `<h2>` get a line.
10. Math, colour through math (`$\color{..}\text{..}$`) and Mermaid render on github.com but not in the phone app.
    Mermaid: use `flowchart RL` for Arabic flows.
11. Arabic heading anchors work: `[الرابط](#البدء-السريع)`. Keep vowel marks exactly as in the heading.
12. Pictures: always put the full text in `alt`. The phone app loads only a plain `<img>`: not `<picture>`, not
    `#gh-dark-mode-only`. So use one picture that reads on dark and light (own background, or a colour like GitHub
    blue `#2f81f7`).
    - **12a.** GitHub alerts: write the Arabic text as `> <p dir="rtl">...</p>` (the alert itself must stay outside the div);
      without it the phone app shows it left to right.
    - **12b.** Never `align="right"` for Arabic (the phone app scrambles it): use `dir="rtl"` on a div, `<p>` or heading. A
      centered line that mixes Arabic and English needs `dir="rtl"` on its element (`<h4 dir="rtl">`). In a bilingual
      `Arabic · English` line whose Arabic part ends with a Latin word, put `&rlm;` after the Arabic part
      (`العربية على GitHub&rlm; · Arabic on GitHub`), or the word joins the English.
    - **12c.** Justified Arabic paragraphs (both edges straight, like Word's Justify): `<div dir="rtl" align="justify">`
      (test T36). The browser widens spaces (no kashida); best for long paragraphs. Phone app not verified.
    - **12d.** Several pictures on one line start from the left on the website, even in the RTL div: put them in
      `<p dir="rtl">`, with no blank line inside it. Captions: a table row under the pictures, or `<br>` and the text in `<p align="center" dir="rtl">`,
      never `<figure>` (removed). Text drawn in a picture: at least 1/30 of its width, or it can't be read on a phone. In an
      SVG: `direction="rtl"` on every `<text>`, and the font built into the file (T51).
13. A chosen Arabic font or an Arabic alert title is only possible as a picture (rule 12), text in `alt`. An
    Arabic alert title: `code/arabic_cards.py alert` (bar, icon and title on the right), the text under it as real text.
    `code/typing_svg.py --font <Google font>` makes such a picture, written from the right (rule 13a); `--still` draws
    the lines at once with no animation (for a fixed heading such as the opening).

## Picture services (banners, badges, cards)

**13a.** Most services draw their pictures left to right. For right-to-left pictures, make them in the repo:
`code/typing_svg.py` (typing text, written from the right, Google font built in), `code/arabic_cards.py` (badge with
the label on the right, stats card, quote card, alert head, activity graph) and `code/ornaments.py` (manuscript ornaments) (tests S3–S5, S7,
S14). Badges: never shields.io (it pulls Arabic letters apart and reverses them); badgen.net and the komarev counter
draw the letters right but put the label on the left. capsule-render banners take Arabic. Stats cards:
streak-stats `locale=ar` is fully RTL. Ornament characters typed as text (S15): `ღ ꕥ ꧁ ꧂ ࿐` are letters of other
scripts, so a line that starts with one turns left to right: start it with `&rlm;`, and type `꧂` before `꧁`.
Picture text that mixes Arabic with a Latin word: wrap it in RLI…PDI (`%E2%81%A7`…`%E2%81%A9` in the URL), or
the Latin word lands on the wrong side (test S13). Details: `docs/en/styles.md`.

## Fields outside Markdown

14. About text: `RLI + Arabic + RLM + " · " + English + LRM + PDI`, with the first ~30 characters of the English
    joined by NBSP;
    Arabic part about 35 letters or less (one line). No new lines (API refuses), no U+2028, no flag emoji.
    `code/arabic_text.py about` builds it.
15. Issue, PR, release and label titles that mix Arabic with Latin words, numbers or brackets: wrap the whole title
    in RLI … PDI. A bilingual `Arabic · English` title is wrapped whole, like the About text: RLI + Arabic + RLM +
    ` · ` + English + LRM + PDI, so lists show the Arabic on the right, read first (T37, T46).
    `code/arabic_text.py title` does both.
    - **15a.** Commit messages: plain left-to-right text, no Markdown, no auto direction, RLM does nothing. Wrap every line that
      has Arabic in RLI…PDI (one with a Latin word, number or full stop scrambles without it); a bilingual title is wrapped whole, as in rule
      15 (`code/arabic_text.py commit`). CSV files show as left-to-right tables; notebook Markdown cells ignore
      `dir="rtl"` (tests T37–T39).
    - **15b.** Discussion titles, category names, poll questions and options, Gist descriptions: left-to-right fields, wrap
      the Arabic in RLI…PDI, a bilingual line whole as in rule 15 (T41, T42, T46). Search matches letters exactly: no tatweel or vowel marks in titles or
      words people will search for (T40).
16. Release notes: Arabic part inside `<div dir="rtl">` (release notes get no automatic direction), then `---`, then
    the English part. Wiki pages, `_Sidebar.md` and `_Footer.md` get no automatic direction either: Arabic inside
    the RTL div (`&rlm;` does nothing). Wiki page titles are left to right: an Arabic-only name, or the name in RLI…PDI
    (the marks become part of the page URL) (T43).

## Names

17. Repo names and topics: ASCII only (Arabic becomes `-` in repo names; Arabic topics are refused).
18. Branches, files and folders: prefer ASCII (Arabic works but links become percent-encoded).
19. Tags: `vX.Y.Z` when anything parses versions. If Arabic is wanted: Arabic word + Western digits
    (`إصدار-1.2.0`). Never Arabic-Indic digits in a tag (the zip download loses the version).

## Before you finish

20. Run `python code/check_arabic_md.py <files or folders>` and fix every ERROR and WARN. `--fix` repairs most of them in the
    files themselves. Do the rest by hand. A deliberate mistake (a "before"
    example) goes between `<!-- check-arabic: off -->` and `<!-- check-arabic: on -->`; nothing there is reported.
    - **20a.** If you can drive a browser: open the page on github.com, paste `code/page_audit.js` into the console, run
      `auditArabic("web")` and `auditArabic("phone")`, and fix every finding.
21. Render with `gh api -X POST markdown -f mode=gfm -F text=@FILE` (or the web page) and check that alerts rendered.
