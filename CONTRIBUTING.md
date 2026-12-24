<div dir="rtl">

# المساهمة

شكرًا لاهتمامك. هذا الدليل يقوم على الاختبار، فكل قاعدة فيه جُرّبت على موقع GitHub، ونتائج تطبيق الهاتف من لقطات حقيقية أو من أداة تحاكيه.

- **وجدت عرضًا خاطئًا؟** افتح مشكلة بالنموذج «عرض خاطئ»، واذكر الصفحة والمكان (الموقع أو التطبيق)، وأرفق لقطة شاشة إن استطعت.
- **هل لديك طريقة أفضل؟** اكتب الحالة اختبارًا جديدًا في آخر &lrm;`tests/lab.md`&lrm; بالرقم التالي (مثل T55)، فيه الطريقة المعتادة والحل، ثم اربط القاعدة به في الدليلين.
- **هل لديك كلمة عربية أصح لمصطلح؟** انظر [مسرد المصطلحات](docs/glossary.md) و[مسرد العتاد والذكاء الاصطناعي](docs/glossary-hardware.md)، ثم افتح مشكلة بالنموذج «مصطلح» واذكر الكلمة ومصدرها. وأكثر الكلمات حاجةً إلى رأيك ما كانت حاله «؟».
- **هل تترجم صفحة؟** اتبع [خطوات الترجمة](docs/ar/translation.md).
- **غيّرت قاعدة؟** غيّرها في الدليلين العربي والإنجليزي معًا، وفي &lrm;`AGENTS.md`&lrm;، حتى لا تختلف النسخ.
- **قبل الإرسال:** شغّل أداة الفحص والاختبارات بنفسك، فهي لا تعمل آليًا على طلبات السحب في هذا المستودع الآن، ثم افتح صفحتك على GitHub وشغّل &lrm;`page_audit.js`&lrm; كما في القسم 10 من الدليل.
- **مثال خاطئ عمدًا؟** ضعه بين &lrm;`<!-- check-arabic: off -->`&lrm; و&lrm;`<!-- check-arabic: on -->`&lrm;، فلا تُبلّغ عنه أداة الفحص. أما &lrm;`page_audit.js`&lrm; فتُبلّغ عنه دائمًا، لأن GitHub يحذف التعليقات من الصفحة.

</div>

```powershell
python code/check_arabic_md.py README.md docs
python code/check_arabic_md.py --words README.md docs/ar docs/en
python code/test_tools.py
python code/test_docs.py
```

<div dir="rtl">

في النص العربي اكتب «GitHub» بحروفه اللاتينية، واستعمل علامات الترقيم العربية (، ؛ ؟)، والعربية الفصحى.

بمساهمتك توافق على أن يكون عملك بترخيص [MIT](LICENSE).

</div>

---

# Contributing

Thank you for your interest. This guide is built on tests: every rule was checked on github.com, and phone-app results
come from real screenshots or from a tool that copies the app.

- **Found something that renders wrong?** Open an issue with the "Wrong rendering" form: the page, where you saw it
  (website or app), and a screenshot if you can.
- **Know a better way?** Add it as a new test at the end of `tests/lab.md` with the next number (T55, ...), showing the
  usual way and the fix, then link the rule to it in both guides.
- **Know a better Arabic word for a term?** See the [glossary](docs/glossary.md#glossary) and the [hardware and AI glossary](docs/glossary-hardware.md#hardware-and-ai-glossary), then open an issue with
  the "Term" form: the word and its source. The words marked ؟ need your opinion most.
- **Translating a page?** Follow the [translation steps](docs/en/translation.md).
- **Changed a rule?** Change it in the Arabic and English guides and in `AGENTS.md` together, so they never disagree.
- **Before you send:** run the checker and the tests yourself, because they do not run automatically on pull requests in
  this repo for now. Then open your page on GitHub and run `page_audit.js` as in section 10 of the guide.
- **A deliberate mistake?** Put it between `<!-- check-arabic: off -->` and `<!-- check-arabic: on -->` and the checker
  won't report it. `page_audit.js` still will, because GitHub removes comments from the page.

```powershell
python code/check_arabic_md.py README.md docs
python code/check_arabic_md.py --words README.md docs/ar docs/en
python code/test_tools.py
python code/test_docs.py
```

In Arabic text write "GitHub" in Latin letters, and use Arabic punctuation (، ؛ ؟) and Modern Standard Arabic.

By contributing you agree that your work is licensed under the [MIT License](LICENSE).
