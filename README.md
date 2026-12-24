<div align="center">

<img src="docs/assets/opening-kufic.svg" width="560" alt="بسم الله الرحمن الرحيم، والصلاة والسلام على رسول الله"><a name="top"></a>

<h4 dir="rtl">العربية على GitHub&rlm; · Arabic on GitHub</h4>

<a href="LICENSE"><img src="docs/assets/badges/license.svg" alt="الترخيص: MIT · License: MIT"></a> <a href="tests/lab.md"><img src="docs/assets/badges/tests.svg" alt="الاختبارات: 54 · Tests: 54"></a>

<div dir="rtl">

[ابدأ من هنا](#ابدأ-من-هنا) · [قبل وبعد](#قبل-القاعدة-وبعدها) · [الخلاصة](#الخلاصة) · [الأدوات](#الأدوات) · [الدليل الكامل](docs/ar/guide.md) · [English](#english)

</div>

</div>

<div dir="rtl">

تكتب ملفًا تمهيديًا بالعربية، فتنتقل النقطة إلى أول السطر، وتبدأ أعمدة الجدول من اليسار، وتقف القائمة على الجهة الخطأ. هذا المستودع يشرح سبب ذلك ويعطيك الحل: دليل، وأداة تفحص ملفاتك، وقالب جاهز، وقواعد لأدوات الذكاء الاصطناعي، ومسردان للمصطلحات.

كل قاعدة هنا جُرّبت على github.com، ولأكثرها اختبار حي في [صفحة الاختبارات](tests/lab.md). ونتائج تطبيق الهاتف (Android) من لقطات حقيقية حيث ذُكر ذلك، وإلا فمن أداة تحاكيه.

### ابدأ من هنا

| ما تريده | أين تجده |
|---|---|
| كتابة ملف تمهيدي جديد بالعربية والإنجليزية | [القالب الجاهز](templates/README.ar-en.md) |
| ترجمة ملف تمهيدي إلى العربية | [خطوات الترجمة](docs/ar/translation.md) |
| إصلاح صفحة عربية يختل عرضها | [أداة الفحص](#الأدوات) مع الخيار &lrm;`--fix`&lrm;، ثم [الدليل الكامل](docs/ar/guide.md) |
| فحص كل طلب سحب في مستودعك آليًا | [إجراء GitHub](#الفحص-في-كل-طلب-سحب) |
| أن تكتب أداة الذكاء الاصطناعي عربية تظهر صحيحة | ملف القواعد [AGENTS.md](AGENTS.md)، والفهرس [llms.txt](llms.txt) |
| تزيين الملف التمهيدي: لافتات وشارات وبطاقات | [صفحة الأنماط](docs/ar/styles.md) |
| استعمال طراز مأخوذ من الكتاب العربي القديم | [الطراز التراثي](docs/ar/heritage.md) |
| الكلمة العربية لمصطلح إنجليزي | [مسرد المصطلحات](docs/glossary.md)، و[مسرد العتاد والذكاء الاصطناعي](docs/glossary-hardware.md) |

### قبل القاعدة وبعدها

أمثلة حية: انظر كيف يعرضها GitHub على هذه الصفحة الآن.

**1. سطر عربي يبدأ بكلمة لاتينية** ([T2](tests/lab.md#t2))

✘ بلا علامة، فيقف السطر على اليسار وتنتقل نقطته:

<!-- check-arabic: off -->

GitHub هو الموقع الذي تُعرض عليه هذه الصفحة.

<!-- check-arabic: on -->

✔ مع &lrm;`&rlm;`&lrm; في أوله:

&rlm;GitHub هو الموقع الذي تُعرض عليه هذه الصفحة.

**2. جدول عربي** ([T6](tests/lab.md#t6))

✘ خارج وسم الاتجاه، فتبدأ أعمدته من اليسار:

</div>

<!-- check-arabic: off -->

| الأداة | عملها |
|---|---|
| الفحص | يجد الأخطاء في ملفاتك |
| العلامات | يضعها في العناوين |

<!-- check-arabic: on -->

<div dir="rtl">

✔ داخل &lrm;`<div dir="rtl">`&lrm;:

| الأداة | عملها |
|---|---|
| الفحص | يجد الأخطاء في ملفاتك |
| العلامات | يضعها في العناوين |

**3. قائمة يبدأ بندها الأول بكلمة لاتينية** ([T49](tests/lab.md#t49))

✘ القائمة كلها تتبع بندها الأول، فتقف في الموقع على اليسار (وفي تطبيق الهاتف يصلحها وسم الاتجاه):

<!-- check-arabic: off -->

- GitHub يأخذ اتجاه القائمة من أول بند فيها.
- وهذا البند يتبعه وإن بدأ بالعربية.

<!-- check-arabic: on -->

✔ البند الأول يبدأ بالعربية:

- يأخذ GitHub اتجاه القائمة من أول بند فيها.
- وهذا البند يتبعه.

ومن الأمثلة الحية أيضًا: [عنوان عربي للتنبيه](docs/ar/heritage.md#-الفوائد-والتنبيهات)، و[عنوان بلغتين في القوائم](tests/lab.md#t46).

[↑ إلى الأعلى](#top)

### الخلاصة

1. السطر العربي يقف على اليمين وحده، لأن GitHub يأخذ اتجاه كل فقرة من أول حرف فيها.
2. إن بدأ السطر العربي بكلمة لاتينية أو بعلم دولة أو برمز تعبيري مصنوع من حروف (مثل 🆕) فابدأه بالعلامة &lrm;`&rlm;`&lrm;.
3. ضع القسم العربي داخل &lrm;`<div dir="rtl">`&lrm;، فتطبيق الهاتف والجداول وملاحظات الإصدار تحتاجه، واترك سطرًا فارغًا بعد وسم الفتح وبعد وسم الإغلاق.
4. أغلق وسم الاتجاه قبل كتل الشيفرة وقبل تنبيهات GitHub، ثم افتحه بعدها.
5. تجنّب في العربية: الاقتباس &lrm;`>`&lrm;، وحواشي GitHub &lrm;`[^1]`&lrm;، والمائل، وقوائم المهام.
6. وصف المستودع والعناوين حقول من اليسار إلى اليمين، فضعها بين علامتي RLI وPDI، والعنوان ذو اللغتين يوضع كله بينهما كالوصف، فيظهر النص العربي على اليمين (الأداة &lrm;`code/arabic_text.py`&lrm; تفعل ذلك).
7. أسماء المستودعات والمواضيع بالإنجليزية، ووسم الإصدار (tag) العربي كلمة عربية مع أرقام مغربية (123).
8. اكتب النص كاملًا في الوصف البديل لكل صورة، وانظر إلى صفحتك في تطبيق الهاتف أيضًا.
9. القائمة تأخذ اتجاهها من بندها الأول، فابدأه بالعربية أو بالعلامة &lrm;`&rlm;`&lrm;، ولا تترك فيها سطرًا فارغًا.
10. عنوان التنبيه العربي لا يكون إلا صورة، والنص تحتها نص حقيقي.
11. المصطلح اللاتيني الذي يبدأ أو ينتهي برمز، مثل &lrm;`C++`&lrm; و&lrm;`Python 3.10+`&lrm;، ينتقل رمزه إلى الجهة الأخرى. فضع &lrm;`&lrm;`&lrm; في جهة الرمز.

سبب كل قاعدة ومثالها في [الدليل الكامل](docs/ar/guide.md).

[↑ إلى الأعلى](#top)

### الأدوات

تحتاج الأدوات Python 3.10 أو أحدث، ولا تحتاج حزمًا إضافية. استنسخ المستودع ثم افحص ملفك، فتذكر لك الأداة سطر كل ملاحظة وسببها، وبالخيار &lrm;`--fix`&lrm; تصلح أكثرها في الملف نفسه:

</div>

```powershell
git clone https://github.com/alequab/al-arabiya-arabic-on-github
cd al-arabiya-arabic-on-github
python code/check_arabic_md.py PATH/TO/README.md
python code/check_arabic_md.py --fix PATH/TO/README.md
```

<div dir="rtl">

| الأداة | عملها |
|---|---|
| [`code/check_arabic_md.py`](code/check_arabic_md.py) | تفحص ملفات Markdown، وتصلح أكثر ما تجده بالخيار &lrm;`--fix`&lrm; (يغيّر الملف). والخطأ المقصود يوضع بين &lrm;`<!-- check-arabic: off -->`&lrm; و&lrm;`<!-- check-arabic: on -->`&lrm; فلا تُبلّغ عنه. ومع &lrm;`--words`&lrm; تنصح أيضًا بكلمة المسرد بدل غيرها |
| [`code/page_audit.js`](code/page_audit.js) | تفحص صفحة على github.com كما يعرضها الموقع وكما يعرضها تطبيق الهاتف. تُلصق في وحدة التحكم في المتصفح، ثم يُشغَّل &lrm;`auditArabic("web")`&lrm; ثم &lrm;`auditArabic("phone")`&lrm; |
| [`code/arabic_text.py`](code/arabic_text.py) | تضع العلامات الخفية في [وصف المستودع والعناوين ورسائل الإيداعات](docs/ar/guide.md#7-الحقول-خارج-markdown-الوصف-والعناوين-والتصنيفات-والإصدارات) |
| [`code/arabic_cards.py`](code/arabic_cards.py) | ترسم من اليمين إلى اليسار: شارة، وبطاقة إحصاءات، ورسم نشاط، وبطاقة اقتباس، ورأس تنبيه بعنوان عربي |
| [`code/typing_svg.py`](code/typing_svg.py) | ترسم بخط عربي نصًا متحركًا يُكتب أمامك، أو ثابتًا بالخيار &lrm;`--still`&lrm; |
| [`code/ornaments.py`](code/ornaments.py) | ترسم زخارف المخطوطات |
| [`code/make-font-samples.ps1`](code/make-font-samples.ps1) | ترسم بخطوط Windows صورًا لنص عربي تُقرأ في الوضعين الداكن والفاتح |

#### الفحص في كل طلب سحب

أضف هذا الملف إلى مستودعك باسم &lrm;`.github/workflows/arabic.yml`&lrm;، فيفحص إجراء GitHub (GitHub Action) ملفاتك مع كل دفع وكل طلب سحب، ويضع كل ملاحظة على سطرها:

</div>

```yaml
name: arabic
on: [push, pull_request]
permissions:
  contents: read
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: alequab/al-arabiya-arabic-on-github@main
        with:
          paths: README.md
```

<div dir="rtl">

ويمكنك أن تضيف مجلدات بعد &lrm;`README.md`&lrm; وبينها مسافات، مثل `README.md docs`. وإن حذفت &lrm;`paths`&lrm; فحص كل ملفات &lrm;`.md`&lrm; في المستودع. ويفشل الفحص عند أي خطأ (ERROR) أو تحذير (WARN). وإن أضفت &lrm;`words: true`&lrm; تحت &lrm;`paths`&lrm; نصحك أيضًا بكلمات المسرد، ولا يفشل الفحص بسببها. جُرّب الإجراء على Linux وWindows، ولم يُجرَّب بعد على macOS.

[↑ إلى الأعلى](#top)

### المساهمة والترخيص

وجدت عرضًا خاطئًا، أو عندك كلمة أصح لمصطلح؟ انظر [طريقة المساهمة](CONTRIBUTING.md). والمستودع كله بترخيص [MIT](LICENSE): انسخه وعدّله واستعمله كما تشاء، مع إبقاء إشعار الترخيص.

الإصدارات ووسوم الإصدار والفروع والمشكلات والنقاشات في هذا المستودع مواد اختبار، تحيل إليها صفحة الاختبارات شواهدَ، ومنها المشكلات المفتوحة «البرنامج لا يفتح».

[↑ إلى الأعلى](#top)

</div>

<div align="center" dir="rtl">

ـــــــــ ۞ ـــــــــ

</div>

<a name="english"></a>

[Start here](#start-here) · [Before and after](#before-and-after) · [Summary](#summary) · [Tools](#tools) · [Full guide](docs/en/guide.md) · [العربية](#top)

You write a README in Arabic. The full stop jumps to the start of the line, the table's columns start from the left, and
the list sits on the wrong side. This repo explains why and gives you the fix: a guide, a tool that checks your files, a
ready template, rules for AI tools, and two glossaries.

Every rule here was tested on github.com, and most have a live test on the [test page](tests/lab.md). Phone-app (Android)
results come from real screenshots where marked, otherwise from a tool that copies the app.

### Start here

| What you want | Where it is |
|---|---|
| Write a new README in Arabic and English | [Ready template](templates/README.ar-en.md) |
| Translate a README into Arabic | [Translation steps](docs/en/translation.md) |
| Fix an Arabic page that shows wrong | [The checker](#tools) with `--fix`, then the [full guide](docs/en/guide.md) |
| Check every pull request in your repo automatically | [GitHub Action](#check-every-pull-request) |
| Have your AI tool write Arabic that shows right | The rules file [AGENTS.md](AGENTS.md) and the index [llms.txt](llms.txt) |
| Decorate a README: banners, badges, cards | [Styles](docs/en/styles.md) |
| Use a style taken from the classical Arabic book | [Heritage style](docs/en/heritage.md) |
| Find the Arabic word for an English term | [Glossary](docs/glossary.md#glossary) and [hardware and AI glossary](docs/glossary-hardware.md#hardware-and-ai-glossary) |

### Before and after

Live examples: see how GitHub shows them on this page right now.

**1. An Arabic line that starts with a Latin word** ([T2](tests/lab.md#t2))

✘ No mark: the line sits on the left and its full stop moves.

<!-- check-arabic: off -->

GitHub هو الموقع الذي تُعرض عليه هذه الصفحة.

<!-- check-arabic: on -->

✔ With `&rlm;` at the start:

<div dir="rtl">

&rlm;GitHub هو الموقع الذي تُعرض عليه هذه الصفحة.

</div>

**2. An Arabic table** ([T6](tests/lab.md#t6))

✘ Outside the RTL div: the columns start from the left.

<!-- check-arabic: off -->

| الأداة | عملها |
|---|---|
| الفحص | يجد الأخطاء في ملفاتك |
| العلامات | يضعها في العناوين |

<!-- check-arabic: on -->

✔ Inside `<div dir="rtl">`:

<div dir="rtl">

| الأداة | عملها |
|---|---|
| الفحص | يجد الأخطاء في ملفاتك |
| العلامات | يضعها في العناوين |

</div>

**3. A list whose first item starts with a Latin word** ([T49](tests/lab.md#t49))

✘ The whole list follows its first item, so on the website it sits on the left (in the phone app the RTL div puts it
right).

<div dir="rtl">

<!-- check-arabic: off -->

- GitHub يأخذ اتجاه القائمة من أول بند فيها.
- وهذا البند يتبعه وإن بدأ بالعربية.

<!-- check-arabic: on -->

</div>

✔ The first item starts with Arabic:

<div dir="rtl">

- يأخذ GitHub اتجاه القائمة من أول بند فيها.
- وهذا البند يتبعه.

</div>

More live examples: [an Arabic title for an alert](docs/en/heritage.md#copy-paste-parts) and
[a bilingual title in lists](tests/lab.md#t46).

[↑ Back to top](#top)

### Summary

1. An Arabic line sits on the right by itself: GitHub takes each paragraph's direction from its first letter.
2. If an Arabic line starts with a Latin word, a country flag or an emoji made of letters (such as 🆕), start it with `&rlm;`.
3. Put the Arabic section in `<div dir="rtl">` (the phone app, tables and release notes need it), with a blank line after the
   opening tag and after the closing one.
4. Close that div before code blocks and GitHub alerts, and reopen it after.
5. Avoid in Arabic: `>` quotes, `[^1]` footnotes, italic, task lists.
6. The About text and titles are left-to-right fields: wrap them in RLI…PDI. Wrap a bilingual title whole, like the About
   text, so the Arabic shows on the right (`code/arabic_text.py` does it).
7. Repo names and topics in English; an Arabic tag is an Arabic word with Western digits.
8. Put the full text in every picture's alt text, and look at your page in the phone app too.
9. A list takes its direction from its first item: start it with Arabic or `&rlm;`, and leave no blank line in the list.
10. An Arabic alert title is only possible as a picture; the text under it stays real text.
11. A Latin term that starts or ends with a symbol, such as `C++` or `Python 3.10+`, loses the symbol to the other side. Put
    `&lrm;` on the symbol's side.

The [full guide](docs/en/guide.md) has the reason and an example for each rule.

[↑ Back to top](#top)

### Tools

The tools need Python 3.10 or newer and no extra packages. Clone the repo, then check your file. The checker prints the
line and the reason for each problem, and with `--fix` it repairs most of them in the file itself:

```powershell
git clone https://github.com/alequab/al-arabiya-arabic-on-github
cd al-arabiya-arabic-on-github
python code/check_arabic_md.py PATH/TO/README.md
python code/check_arabic_md.py --fix PATH/TO/README.md
```

| Tool | What it does |
|---|---|
| [`code/check_arabic_md.py`](code/check_arabic_md.py) | Checks Markdown files, and repairs most of what it finds with `--fix` (this changes the file). Put a deliberate mistake between `<!-- check-arabic: off -->` and `<!-- check-arabic: on -->`, and it is not reported. With `--words` it also advises on words the glossary replaced |
| [`code/page_audit.js`](code/page_audit.js) | Checks a github.com page as the website shows it and as the phone app shows it. Paste it into the browser console, then run `auditArabic("web")` and `auditArabic("phone")` |
| [`code/arabic_text.py`](code/arabic_text.py) | Puts the invisible marks in the [About text, titles and commit messages](docs/en/guide.md#7-fields-outside-markdown-about-titles-labels-releases) |
| [`code/arabic_cards.py`](code/arabic_cards.py) | Draws right to left: a badge, a stats card, an activity graph, a quote card and an alert head with an Arabic title |
| [`code/typing_svg.py`](code/typing_svg.py) | Draws typing text in an Arabic font, or still text with `--still` |
| [`code/ornaments.py`](code/ornaments.py) | Draws manuscript ornaments |
| [`code/make-font-samples.ps1`](code/make-font-samples.ps1) | Draws Arabic text in Windows fonts as pictures that read on dark and light pages |

#### Check every pull request

Add this file to your repo as `.github/workflows/arabic.yml`. The GitHub Action then checks your files on every push and
pull request, and puts each finding on its line:

```yaml
name: arabic
on: [push, pull_request]
permissions:
  contents: read
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: alequab/al-arabiya-arabic-on-github@main
        with:
          paths: README.md
```

You can add folders after `README.md`, with spaces between them, such as `README.md docs`. Without `paths` it checks every
`.md` file in the repo. The check fails on any ERROR or WARN. Add `words: true` under
`paths` to also get advice on glossary words, which never fails the check. The Action was tested on
Linux and Windows, and not yet on macOS.

[↑ Back to top](#top)

### Contributing and license

Found something that shows wrong, or know a better word for a term? See [how to contribute](CONTRIBUTING.md). The whole
repo is under the [MIT license](LICENSE): copy it, change it and use it as you like, and keep the license notice.

The releases, tags, branches, issues and discussions in this repo are test fixtures that the test page links to as
evidence. They include the open issues titled "The program does not open".

[↑ Back to top](#top)
