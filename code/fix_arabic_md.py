"""The repairs behind check_arabic_md.py --fix: what can be put right without changing what the page says.

Every repair starts from a finding of the checker, so a file with no findings stays as it is and a second run changes
nothing. Left for you, because someone has to choose: quotes, italic, task lists, footnotes, <picture>, shields.io badges,
missing alt text, code (not a comment) that starts with Arabic, and code blocks or alerts inside another HTML element of the RTL div.
"""
import re

from check_arabic_md import (ALERT, ALIGN_RIGHT, ARABIC, ARABIC_RANGE, AUTO_DIR_TAG, CENTER_ATTR, CODE_SPAN, DIGIT_GROUPS, DIV_TAG,
                             FENCE, HYPHEN_NUMBER, LATIN_ACROSS, LATIN_LETTER, LIST_ITEM, LRI_END, LRM_END, LRM_START, LTR_ATTR,
                             QUOTE, RTL_ATTR, check_text, elements_starting_ltr, first_strong, is_arabic_line, loose_codes, loose_terms,
                             no_code_or_tags, reversed_numbers, runs, shown_text, walk)

LRI, PDI, RLM, LRM = "&#x2066;", "&#x2069;", "&rlm;", "&lrm;"
MARKUP = re.compile(r"^\s*(?:>\s?)*\s*(?:#{1,6}\s+|[-*+]\s+(?:\[[ xX]\]\s+)?|\d+[.)]\s+)?")     # before the text of a line
HOLDER = re.compile(r"<(?:div|table|details|summary|td|th|li|section|p|h[1-6]|blockquote|center)\b[^>]*>", re.I)
# A comment that starts with Arabic, by the sign of the language: # in shell, Python and YAML, // in JavaScript, -- in SQL.
COMMENT = re.compile(r"^(\s*(?:#+|//+|--|;+|%+|<!--|/\*+|\*|::)\s*)(?=[^\sA-Za-z])")
CLOSING = re.compile(r"^\s*</[a-z0-9]+\s*>\s*$", re.I)
OPENING = re.compile(r"^\s*<(?:div|details|section|td|th|blockquote|center)\b[^>]*>\s*$|</summary\s*>\s*$", re.I)


def rules_at(lines, *rules):
    """Line numbers of these findings, last line first, so that the numbers above a changed line stay right."""
    return sorted({n for _, n, _, rule, _ in check_text("", lines, every=True) if rule in rules}, reverse=True)


def joined(*parts):
    """The parts one under the other, with one blank line between them."""
    out = []
    for part in parts:
        if out and part:
            while out and not out[-1].strip():
                out.pop()
            while part and not part[0].strip():
                part = part[1:]
            out.append("")
        out += part
    return out


# --- repairs inside one line -------------------------------------------------------------------------------------

def mark_start(line):
    """&rlm; before the text of the line, after its list, heading or quote mark."""
    at = MARKUP.match(line).end()
    return line[:at] + RLM + (" " if line[at:at + 1] == "$" else "") + line[at:]


def isolate_numbers(line):
    for m in reversed(list(DIGIT_GROUPS.finditer(no_code_or_tags(line)))):
        if not LRI_END.search(line[:m.start()]) and not ARABIC_RANGE.fullmatch(m.group(0)):
            line = line[:m.start()] + LRI + line[m.start():m.end()] + PDI + line[m.end():]
    return line


def isolate_dates(line, above):
    """Isolate the numbers that the checker says are reversed, each one tried in turn."""
    while bad := len(reversed_numbers(line, above)):
        spans = [m.span() for m in CODE_SPAN.finditer(line)]
        for m in HYPHEN_NUMBER.finditer(line):
            a, b = next((s for s in spans if s[0] < m.start() < s[1]), m.span())          # in code: around the code
            new = line[:a] + LRI + line[a:b] + PDI + line[b:]
            if len(reversed_numbers(new, above)) < bad:
                line = new
                break
        else:
            return line
    return line


def keep_codes_whole(line):
    for m, mixed in reversed(list(loose_codes(line))):
        before, after = line[:m.start()], line[m.end():]
        if mixed:
            line = before + LRI + m.group(0) + PDI + after
        else:
            line = (before + ("" if LRM_END.search(before) else LRM) + m.group(0)
                    + ("" if LRM_START.match(after) else LRM) + after)
    return line


def keep_terms_whole(line):
    for _, at, _ in sorted(loose_terms(line), key=lambda x: -x[1]):
        line = line[:at] + LRM + ("\\" if line[at] == "~" else "") + line[at:] if at < len(line) else line + LRM
    return line                                                 # \~: after the mark, two of them would strike the text out


def is_english(text):
    return bool(LATIN_LETTER.search(shown_text(text))) and not is_arabic_line(text)


def outside_code(line, change):
    """The line with change() applied to the pieces that are not inline code."""
    out, end = "", 0
    for m in CODE_SPAN.finditer(line):
        out += change(line[end:m.start()]) + m.group(0)
        end = m.end()
    return out + change(line[end:])


def add_dir(line, wanted):
    """dir="rtl" in the last tag before the Arabic that wanted() accepts and that has no direction yet."""
    arabic = ARABIC.search(CODE_SPAN.sub(lambda m: " " * len(m.group(0)), line))
    tags = [m for m in HOLDER.finditer(line) if wanted(m.group(0)) and not RTL_ATTR.search(m.group(0))
            and not LTR_ATTR.search(m.group(0)) and (not arabic or m.start() < arabic.start())]
    if not tags:
        return line
    at = tags[-1].end() - 1
    return line[:at] + ' dir="rtl"' + line[at:]


def right_to_rtl(piece):
    def change(m):
        tag = m.group(0)
        if tag[:4].lower() == "<img" or not ALIGN_RIGHT.search(tag):
            return tag
        return re.sub(ALIGN_RIGHT.pattern + "[\"']?", "" if RTL_ATTR.search(tag) else 'dir="rtl"', tag, flags=re.I)
    return re.sub(r"<\w[^>]*>", change, piece)


def mark_comment(lines, n):
    """An invisible left-to-right mark in the Arabic comment that starts the code block on line n: the block then runs left
    to right, and the code does the same as before. Not in Markdown, where # is a heading."""
    if re.search(r"(`{3,}|~{3,})\s*(markdown|mdx?)\b", lines[n - 1], re.I):
        return
    for i in range(n, len(lines)):
        if FENCE.match(lines[i]) or first_strong(lines[i]) == "latin":
            return
        if ARABIC.search(lines[i]):
            lines[i] = COMMENT.sub("\\1\u200e", lines[i])
            return


def is_center(tag):
    return bool(CENTER_ATTR.search(tag)) or tag[:7].lower() == "<center"


def inline(lines):
    """The repairs that keep the number of lines."""
    lines, state = list(lines), {at.n: at for at in walk(lines)}
    held = runs(lines, set(rules_at(lines, "outside-rtl-div")))
    for _, n, _, rule, _ in check_text("", lines, every=True):
        line, i = lines[n - 1], n - 1
        if rule in ("starts-ltr", "list-starts-ltr"):
            tags = elements_starting_ltr(lines, n)
            for m in reversed(tags):
                line = line[:m.end() - 1] + ' dir="rtl"' + line[m.end() - 1:]
            lines[i] = line if tags else mark_start(line)
        elif rule == "code-starts-arabic":
            mark_comment(lines, n)
        elif rule == "rlm-math":
            lines[i] = re.sub("(&rlm;|\u200f)\\$", r"\1 $", line, count=1, flags=re.I)
        elif rule == "code-edge-rtl":
            lines[i] = keep_codes_whole(line)
        elif rule == "term-edge-rtl":
            lines[i] = keep_terms_whole(line)
        elif rule == "digit-groups-rtl":
            lines[i] = isolate_numbers(line)
        elif rule == "hyphen-number-rtl":
            lines[i] = isolate_dates(line, lines[i - 1] if i and lines[i - 1].strip() else "")
        elif rule == "latin-across-separator":
            lines[i] = LATIN_ACROSS.sub(rf"\1{RLM}\2", line)
        elif rule == "align-right":
            lines[i] = outside_code(line, right_to_rtl)
        elif rule == "center-mixed-phone":
            if any(is_center(m.group(0)) for m in HOLDER.finditer(line)):
                lines[i] = add_dir(line, is_center)
            else:
                k = next(k for _, what, k in reversed(state[n].open) if what == "center") - 1
                lines[k] = add_dir(lines[k], is_center)
        elif rule == "picture-row-ltr":
            tag = AUTO_DIR_TAG.search(line)
            lines[i] = line[:tag.end() - 1] + ' dir="rtl"' + line[tag.end() - 1:] if tag else mark_start(line)
        elif rule == "outside-rtl-div" and not any(a <= n <= b for a, b, _ in held):
            lines[i] = add_dir(line, lambda tag: True)          # <summary>: no div can hold this line alone
    return lines


# --- repairs that add or move lines ------------------------------------------------------------------------------

def blank_lines(lines):
    lines = list(lines)
    for _, n, _, rule, _ in sorted(check_text("", lines, every=True), key=lambda f: -f[1]):
        if rule == "loose-list" and LIST_ITEM.match(lines[n - 1]):
            above = next((k for k in range(n - 2, 0, -1) if LIST_ITEM.match(lines[k - 1])), 0)
            if not any(FENCE.match(x) for x in lines[above:n - 1]):       # code leaves the list, and the next item needs the line
                del lines[n - 2]
        elif rule == "div-blank-line":
            lines.insert(n, "")
        elif rule == "markdown-in-html" and n > 1 and (CLOSING.match(lines[n - 2]) or OPENING.search(lines[n - 2])):
            lines.insert(n - 1, "")
    return lines


def unnest(lines, n):
    """Take the code block on line n, and what follows it in the same list item, out of the item. The list ends there, and
    goes on after it with its own number: inside an RTL div nothing else keeps the code left to right."""
    out, indent = list(lines), len(lines[n - 1])
    for at in list(walk(lines))[n - 1:]:
        lead = len(at.text) - len(at.text.lstrip())
        if at.kind != "code" and at.text.strip():
            if not lead:
                if out[at.n - 2].strip() and LIST_ITEM.match(at.text):
                    out.insert(at.n - 1, "")                    # right under a paragraph, 2. does not start a list
                break
            indent = min(indent, lead)                          # an outer item: it moves by less
        out[at.n - 1] = lines[at.n - 1][min(indent, lead):]
    return out


def out_of_div(lines, n):
    """Close the RTL div before the code block or alert that starts on line n, and open it again after it."""
    if lines[n - 1][:1] in (" ", "\t"):
        lines = unnest(lines, n)
    seen = list(walk(lines))
    at = seen[n - 1]
    if not at.open or at.open[-1][0] not in ("div", "section") or at.open[-1][1] != "rtl":
        return lines                                            # inside something else too: closing the div breaks it
    name, _, opened = at.open[-1]
    tag, close = lines[opened - 1].strip(), f"</{name}>"
    if not DIV_TAG.fullmatch(tag):
        return lines
    end = n                                                     # the last line of the block
    if at.kind == "fence":
        while end < len(lines) and seen[end].kind == "code":
            end += 1
    else:
        while end < len(lines) and QUOTE.match(lines[end]):
            end += 1
    block = lines[n - 1:end]
    above = max((i for i in range(n - 1) if lines[i].strip()), default=0)
    below = next((i for i in range(end, len(lines)) if lines[i].strip()), len(lines))
    closed = below < len(lines) and lines[below].strip().lower() == close
    head = [lines[:opened - 1]] if above == opened - 1 else [lines[:n - 1], [close]]
    tail = [lines[below + 1:]] if closed else [[tag], lines[below:]]
    return joined(*head, block, *tail)


def alert_text(lines, n):
    """The Arabic text of the alert that line n belongs to, in an RTL div inside the alert."""
    top = n - 1
    while top > 0 and not ALERT.match(lines[top]):
        top -= 1
    end = top + 1
    while end < len(lines) and QUOTE.match(lines[end]):
        end += 1
    body = lines[top + 1:end]
    paragraphs = re.split(r"\n[>\s]*\n", "\n".join(body))
    if any(RTL_ATTR.search(x) or FENCE.match(x) for x in body) or any(is_english(x) for x in paragraphs):
        return lines                                            # partly English or code: someone has to split it
    return lines[:top + 1] + ['> <div dir="rtl">', ">"] + body + [">", "> </div>"] + lines[end:]


def around(lines, first, last):
    """An RTL div around these lines."""
    after = next((k for k in range(last, len(lines)) if lines[k].strip()), 0)
    if after and lines[after][:1] in (" ", "\t") and FENCE.match(lines[after]):
        lines = unnest(lines, after + 1)                        # a code block of the last item: the list ends before it
    return joined(lines[:first - 1], ['<div dir="rtl">'], lines[first - 1:last], ["</div>"], lines[last:])


def structure(lines):
    for n in rules_at(lines, "code-in-rtl-div", "code-in-rtl-div-phone", "alert-in-rtl-div"):
        lines = out_of_div(lines, n)
    for n in rules_at(lines, "alert-arabic-phone"):
        lines = alert_text(lines, n)
    marked = set(rules_at(lines, "outside-rtl-div", "table-outside-rtl-div"))
    for first, last, fits in reversed(runs(lines, marked)):
        lines = around(lines, first, last) if fits else lines
    return lines


def fix_text(lines):
    """The repaired lines. One repair can make the next one possible (a new div, then the code inside it), so go round
    until nothing changes."""
    now = lines
    for _ in range(20):
        new = structure(inline(blank_lines(now)))
        if new == now:
            return now
        now = new
    return lines                                                # it never settled: leave the file alone
