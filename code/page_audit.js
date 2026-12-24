// Audit a rendered Markdown page on github.com for Arabic problems: as the website draws it, and as the GitHub
// Android app draws it.
//
// How to run: open the page on github.com (a file, an issue, a pull request, a discussion), open the browser
// console (F12), paste this whole file, then
//   auditArabic("web")     the page as github.com draws it
//   auditArabic("phone")   the page as the GitHub Android app draws it (changes the page; reload to undo)
// Run "web" first. Browser automation tools can paste it the same way. If Chrome or Edge refuses the paste, type
// allow pasting, press Enter, then paste again.
//
// The phone mode copies what the app was seen doing (2026-11-27, tests T29-T35 of al-arabiya-arabic-on-github,
// matched against real phone screenshots of T29-T34): no dir="auto" on paragraphs (only dir="rtl" set by you counts),
// no <picture>, no #gh-dark-mode-only / #gh-light-mode-only pictures, no math, no Mermaid.
//
// A block counts as Arabic when its own text (not inline code) has more Arabic than Latin, in letters or in words. Inside
// dir="rtl" two Arabic words are enough. Findings: Arabic running left to right, Arabic lists with bullets on the left,
// code running right to left, pictures that failed or that the app won't show, picture rows and hyphenated numbers
// (2026-01-05) in reverse order, a symbol on the wrong side of a Latin word (++C), math / Mermaid the app won't draw,
// alerts left as raw [!NOTE] text, and links to headings that don't exist. Phone mode only: centered or right-aligned
// lines mixing Arabic and Latin with no direction, and Arabic task lists.
function auditArabic(mode) {
  if (mode !== "web" && mode !== "phone") return { error: 'mode must be "web" or "phone"' };
  // Every rendered Markdown block: a file, or the bodies and comments of an issue, PR, release or discussion.
  const roots = [...document.querySelectorAll(".markdown-body")].filter((r) => !r.parentElement.closest(".markdown-body"));
  if (!roots.length) return { error: "no rendered Markdown on this page" };
  if (mode === "web" && document.body.dataset.auditPhone) return { error: "phone mode changed this page: reload, then run web" };
  const AR = /[ء-يٱ-ۓ]/g;
  const LA = /[A-Za-z]/g;
  const count = (t, x) => (t.match(x) || []).length;
  // What languages written in Arabic letters call themselves: a line of links to translations is not Arabic text.
  const NAMES = new Set("العربية عربي فارسی فارسي اردو کوردی كوردی پښتو سنڌي ئۇيغۇرچە".split(" "));
  // More Arabic than Latin, in letters or in words: one long product name can have more letters than the Arabic around it.
  const isArabic = (t, e) => {
    const words = t.split(/[\s|،؛,;:()[\]«»"'·/—–]+/);
    const arabic = words.filter((w) => count(w, AR));
    if (!e.matches("h1,h2,h3,h4,h5,h6") && arabic.every((w) => NAMES.has(w))) return false;
    if (count(t, AR) > count(t, LA)) return true;
    return arabic.length > words.filter((w) => count(w, LA) && !count(w, AR)).length || (arabic.length > 1 && !!e.closest('[dir="rtl"]'));
  };
  const noCode = (e) => {
    const c = e.cloneNode(true);
    c.querySelectorAll("pre").forEach((x) => x.remove());
    return c.textContent;
  };
  const short = (t) => t.replace(/\s+/g, " ").trim().slice(0, 60);
  const ownText = (e) => {
    const c = e.cloneNode(true);
    c.querySelectorAll("code, ul, ol, p, div, table, [data-audit]").forEach((x) => x.remove());
    return c.textContent;
  };
  const hide = (el, what) => {
    const s = document.createElement("span");
    s.dataset.audit = what;
    s.textContent = "[" + what + " not shown] " + (el.alt || el.querySelector?.("img")?.alt || "");
    el.replaceWith(s);
  };
  const findings = [];
  let pending = 0;

  roots.forEach((art, k) => {
    if (mode === "phone") {
      document.body.dataset.auditPhone = "1";
      art.querySelectorAll('[dir="auto"]').forEach((e) => e.removeAttribute("dir"));
      art.querySelectorAll("picture").forEach((p) => hide(p, "picture"));
      art.querySelectorAll("img").forEach((i) => {
        const src = i.getAttribute("data-canonical-src") || i.getAttribute("src") || "";
        if (/#gh-(dark|light)-mode-only/.test(src)) hide(i, "picture");
      });
      art.querySelectorAll("math-renderer").forEach((m) => (m.dataset.audit = "math"));
      art.querySelectorAll('[data-type="mermaid"]').forEach((m) => (m.dataset.audit = "mermaid"));
    }

    const where = (e) => {
      if (e.matches("h1,h2,h3,h4,h5,h6")) return short(e.textContent);
      for (let h = e; h && h !== art; h = h.parentElement) {
        for (let p = h.previousElementSibling; p; p = p.previousElementSibling) {
          const hh = p.matches(".markdown-heading") ? p.querySelector("h1,h2,h3,h4,h5,h6") : null;
          if (hh) return short(hh.textContent);
        }
      }
      return "(top)";
    };
    const block = roots.length > 1 ? "block " + (k + 1) + ": " : "";   // which body or comment on the page
    const add = (problem, e, text) => findings.push({ problem, section: block + where(e), text: short(text || "") });

    art.querySelectorAll("p, li, h1, h2, h3, h4, h5, h6, td, th, summary").forEach((e) => {
      if (e.closest("pre, code, .markdown-alert-title")) return;
      const own = ownText(e);
      const s = getComputedStyle(e);
      if (own.trim() && isArabic(own, e) && s.direction === "ltr") add("Arabic runs left to right", e, own);
      else if (mode === "phone" && s.direction === "ltr" && /[ء-ي]/.test(own) && /[A-Za-z]/.test(own) &&
               /center|right/.test(s.textAlign))   // align="center" computes as -webkit-center
        add("centered line mixing Arabic and Latin, no direction in the phone app", e, own);
    });
    // Two pictures on one line, with no letters, in a right-to-left section: the first must be on the right.
    const holder = "p, li, h1, h2, h3, h4, h5, h6, td, th, div";
    art.querySelectorAll(holder).forEach((e) => {
      if (getComputedStyle(e).direction === "rtl" || !e.closest('[dir="rtl"]') || /\p{L}/u.test(ownText(e))) return;
      const pics = [...e.querySelectorAll("img")].filter((i) => i.closest(holder) === e);
      const wrong = pics.find((x, i) => {
        if (!i) return false;
        const a = pics[i - 1].getBoundingClientRect(), b = x.getBoundingClientRect();
        return a.top < b.bottom && b.top < a.bottom && a.left < b.left;
      });
      if (wrong) add("pictures in a row start from the left", e, pics.map((i) => i.alt).join(" | "));
    });
    const texts = document.createTreeWalker(art, NodeFilter.SHOW_TEXT);
    for (let t; (t = texts.nextNode()); ) {
      if (t.parentElement.closest("pre")) continue;
      const at = (from, to) => {
        const r = document.createRange();
        r.setStart(t, from);
        r.setEnd(t, to);
        return r.getBoundingClientRect();
      };
      const swapped = (a, b) => a.top < b.bottom && b.top < a.bottom && a.left > b.left;     // on one line, a after b
      // 2026-01-05 after an Arabic word: its first group must be left of its last one.
      for (const m of t.data.matchAll(/(?<![\w.:\/-])(?:[0-9]+(?:-[0-9]+){2,}|[0-9]{4}-(?:0[1-9]|1[0-2]))(?![0-9-])/g))
        if (swapped(at(m.index, m.index + m[0].indexOf("-")), at(m.index + m[0].lastIndexOf("-") + 1, m.index + m[0].length)))
          add("number with hyphens in reverse order", t.parentElement, m[0]);
      // C++, C#, Python 3.10+, .NET, --help: the symbol must stay on its own side of the letters.
      if (t.parentElement.closest("code")) continue;
      for (const m of t.data.matchAll(/[A-Za-z][\w.-]*(?:\s+v?\d[\d./]*)?(\+\+?|#)(?![\w+#])/g)) {
        const end = m.index + m[0].length, sign = end - m[1].length;
        if (swapped(at(sign - 1, sign), at(sign, end))) add("symbol on the wrong side of a Latin word", t.parentElement, m[0]);
      }
      for (const m of t.data.matchAll(/(?<![\p{L}\p{N}_.\/~@#$*-])(~?\/|\.{1,2}\/|\.|@|--)(?=[A-Za-z])[\w.\/-]*/gu)) {
        if (!m.index && t.previousSibling) continue;          // `code`/path: the slash belongs to what is before it
        const letter = m.index + m[1].length;
        if (swapped(at(m.index, m.index + 1), at(letter, letter + 1))) add("symbol on the wrong side of a Latin word", t.parentElement, m[0]);
      }
    }
    art.querySelectorAll("ul, ol").forEach((l) => {
      const items = [...l.children].filter((x) => x.matches("li"));
      if (items.length && items.every((x) => isArabic(noCode(x), x)) && getComputedStyle(l).direction === "ltr")
        add("Arabic list with its bullets on the left", l, items[0].textContent);
      if (mode === "phone" && items.some((x) => x.querySelector('input[type="checkbox"]') && isArabic(x.textContent, x)))
        add("task-list checkboxes cover Arabic words in the phone app", l, items[0].textContent);
    });
    art.querySelectorAll("pre").forEach((p) => {
      if (getComputedStyle(p).direction === "rtl") add("code block runs right to left", p, p.textContent);
    });
    art.querySelectorAll("img").forEach((i) => {
      if (!i.complete) pending++;
      else if (i.naturalWidth === 0) add("picture did not load", i, i.alt);
    });
    art.querySelectorAll("[data-audit]").forEach((s) => add(s.dataset.audit + " not shown in the phone app", s, s.textContent));
    // Inside the RTL div it is a paragraph; right under </div> it is bare text ("> [!NOTE]").
    const all = document.createTreeWalker(art, NodeFilter.SHOW_TEXT);
    for (let t; (t = all.nextNode()); )
      if (/^\s*(>\s*)?\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]/m.test(t.data) && !t.parentElement.closest("pre, code"))
        add("alert not drawn (raw [!...] text)", t.parentElement, t.data);
    art.querySelectorAll('a[href^="#"]').forEach((a) => {
      let id = a.getAttribute("href").slice(1);
      try {
        id = decodeURIComponent(id);
      } catch (e) {
        /* keep the raw id */
      }
      const found = (x) => document.getElementById(x) || document.getElementsByName(x).length;
      if (id && !found("user-content-" + id) && !found(id)) add("link to a missing heading", a, "#" + id);
    });
  });
  const result = { mode, page: location.pathname, count: findings.length, findings };
  if (pending) result.note = pending + " picture(s) still loading: wait and run again to check them";
  return result;
}
