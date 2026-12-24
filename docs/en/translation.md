# Translate a README into Arabic

[العربية](../ar/translation.md) · [Guide](guide.md) · [Glossary](../glossary.md#glossary) · [Rules for AI tools](../../AGENTS.md)

These steps take an English README, or any other Markdown page, to an Arabic one that keeps the meaning and shows right
on GitHub. They work the same whether you or an AI tool writes the Arabic.

## 1. Choose the words first

1. List the technical terms in the English text.
2. Take the Arabic word for each one from the [glossary](../glossary.md#glossary) or the
   [hardware and AI glossary](../glossary-hardware.md#hardware-and-ai-glossary).
3. If a term is missing or marked ؟, look for it in a translated program, a dictionary or the title of an Arabic
   Wikipedia article. Check that the source means the same thing: for "package", a
   general dictionary also gives «طرد», which is a parcel.
4. Use one word for each term in the whole text.

## 2. Translate the meaning

- Keep every statement, its conditions and its strength. "Never", "avoid" and "may" are three different things.
- Keep the details: numbers, reasons in brackets, command names, examples and warnings.
- Leave code, commands, file names, links and product names as they are.
- Give the Arabic reader the example itself. Don't write that it is in the English version.
- Follow [The writing itself](guide.md#the-writing-itself) for punctuation, digits and common mistakes.

These four slips are from this repo's own README. The first draft had them, and step 5 found them:

| English | First draft | Problem | Corrected |
|---|---|---|---|
| on every push | مع كل رفع | «الرفع» means upload | مع كل دفع |
| clone the repo | نزّل المستودع | «نزّل» means download, which is not the same thing | استنسخ المستودع |
| an Arabic line that starts with a Latin word | سطر يبدأ بكلمة لاتينية | "Arabic" is missing | سطر عربي يبدأ بكلمة لاتينية |
| the line and the reason for each problem | سطر كل خطأ وسببه | «خطأ» means an error only, so the warnings are left out | سطر كل ملاحظة وسببها |

## 3. Put it on the page

Copy the [ready template](../../templates/README.ar-en.md): the Arabic section in the RTL div, with code blocks and alerts
outside it. If a rule is not clear, see the [guide](guide.md).

## 4. Check the direction and the words

```powershell
python code/check_arabic_md.py --fix --words PATH/TO/README.md
```

- `--fix` repairs most of the direction problems in the file itself. Then fix every `ERROR` and `WARN` that is left: GitHub
  shows those lines wrong.
- Read every `WORD`: the glossary chose another word. This is advice, so keep your word if you mean something else.

The word check knows only the words that the glossary marks ✎, in their usual form. It does not find a wrong word that is
good Arabic, such as the «رفع» above. That is what the next step is for.

## 5. Check the meaning with a fresh reader

The person or AI tool that wrote the translation reads what it meant to write. Give both texts to someone else: a person
who reads both languages, or a new conversation with an AI tool. Use this prompt, then paste the glossary words, the
English and the Arabic after it:

```text
You check an Arabic translation of an English text. Read both, sentence by sentence.
1. Meaning: list each sentence whose meaning is missing, added, changed, stronger or weaker in the Arabic
   (for example "never" became "avoid"). Give the English, the Arabic, the Arabic translated back to English,
   and the problem.
2. Arabic: list what is not Modern Standard Arabic, reads as translated word by word, has a grammar or spelling
   mistake, or uses a word other than the glossary's. Give a corrected version.
3. Lost content: list each rule, number, condition, warning, example or command that is in one text only.
Skip what is right. Do not rewrite the whole text.
```

Check each finding against both texts before you change anything, because the reader can be wrong too. For a long page, give it
one section at a time, so that no part is skimmed.

## 6. Keep the two versions together

When you change one language, change the other in the same commit. If you can't, open an issue that names the section.

---

Previous: [Guide](guide.md) · Next: [README styles](styles.md)
