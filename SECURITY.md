<div dir="rtl">

# سياسة الأمان

هذا المستودع دليل مكتوب بلغة Markdown، ومعه أدوات صغيرة تعمل على جهازك: برامج Python في مجلد &lrm;`code/`&lrm;، والبرنامج النصي &lrm;`page_audit.js`&lrm; الذي تلصقه في وحدة التحكم في المتصفح. لا خادم له، ولا يجمع بيانات أحد.

## النسخة التي نصلحها

نصلح آخر نسخة على الفرع الافتراضي &lrm;`main`&lrm; وحدها، فخذ الأدوات منه دائمًا.

## كيف تتعامل الأدوات مع الشبكة وبياناتك

- &rlm;`code/arabic_cards.py`&lrm;: ينزّل خطه من Google Fonts ويرسل إليها حروف نص الصورة، إلا إن أعطيته &lrm;`--font ''`&lrm;. ولرسم بطاقة الإحصاءات ورسم النشاط يقرأ رمز GitHub من المتغير &lrm;`GITHUB_TOKEN`&lrm; أو من الأمر &lrm;`gh auth token`&lrm;، ويرسله إلى &lrm;`api.github.com`&lrm; وحده. لا يحفظه ولا يطبعه.
- &rlm;`code/typing_svg.py`&lrm;: ينزّل الخط الذي تختاره من Google Fonts، ويرسل إلى Google Fonts حروف النص الذي تكتبه في الصورة.
- &rlm;`code/ornaments.py`&lrm;: مع الخيار &lrm;`--title`&lrm; ينزّل الخط Amiri من Google Fonts، ويرسل إليها حروف العنوان.
- &rlm;`code/check_arabic_md.py`&lrm;: يقرأ الملفات والمجلدات التي تحددها ولا يغيّرها. ومع الخيار &lrm;`--fix`&lrm; يصلح ملفات Markdown منها في مكانها، ولا يكتب في غيرها. ولا يتصل بالشبكة.
- &rlm;`code/page_audit.js`&lrm;: في وضع &lrm;`web`&lrm; يقرأ الصفحة المفتوحة ولا يغيّرها. وفي وضع &lrm;`phone`&lrm; يغيّر الصفحة المفتوحة في متصفحك ليحاكي تطبيق الهاتف، حتى تعيد تحميلها، ولا يحفظ شيئًا. وفي الوضعين لا يرسل من الصفحة شيئًا إلى أي مكان.
- &rlm;`action.yml`&lrm;: يشغّل أداة الفحص في مستودعك على أجهزة GitHub. يقرأ الملفات التي تحددها ويكتب ملاحظاته في سجل التشغيل، ولا يغيّر ملفًا ولا يحتاج رمزًا، ويكفيه إذن القراءة &lrm;`contents: read`&lrm;. ومع &lrm;`@main`&lrm; تأخذ آخر نسخة دائمًا، فإن أردت نسخة لا تتغير فاكتب معرّف الإيداع (SHA) كاملًا مكان &lrm;`main`&lrm;.
- بقية الأدوات لا تتصل بالشبكة.

## تعريف الثغرة الأمنية

- أداة ترسل بياناتك أو رمزك إلى غير المكان المذكور أعلاه، أو تحفظه أو تطبعه.
- أداة تكتب ملفًا أو تحذفه في غير المكان الذي طلبته، أو تشغّل أمرًا من نص تقرؤه.
- &rlm;`page_audit.js`&lrm; يرسل من الصفحة شيئًا، أو يغيّرها في وضع &lrm;`web`&lrm;، أو يبقى ما غيّره في وضع &lrm;`phone`&lrm; بعد إعادة تحميلها.
- مثال في الدليل أو في قالب يعلّم طريقة غير آمنة، كأمر ينزّل برنامجًا من مصدر غير موثوق ثم يشغّله.

## الإبلاغ عن ثغرة أمنية

افتح مشكلة يبدأ عنوانها بكلمة «الأمان» (أو Security)، واذكر الملف والسطر وما يحدث وخطوات تكراره. فإن كان في التفاصيل ما يضر نشره قبل الإصلاح، فاكتب في المشكلة اسم الملف فقط، وأن فيه ثغرة أمنية، ولا تذكر التفاصيل. عندها يفتح القائم على المشروع صفحة خاصة على GitHub ويضيفك إليها لتكملا الحديث بعيدًا عن العامة.

نذكر اسمك في ملاحظات الإصدار الذي فيه الإصلاح، إلا إن طلبت غير ذلك.

## قبل لصق برنامج نصي في المتصفح

خذ &lrm;`page_audit.js`&lrm; من هذا المستودع وحده، واقرأه قبل لصقه. لا تلصق في وحدة التحكم في المتصفح برنامجًا نصيًا أرسله إليك أحد باسم هذا الدليل، فما يُلصق هناك يعمل بحسابك الذي سجّلت به الدخول في تلك الصفحة.

</div>

---

# Security policy

This repo is a guide written in Markdown, with small tools that run on your own computer: Python programs in the
`code/` folder, and the `page_audit.js` script that you paste into the browser console. It has no server and collects
no one's data.

## Supported versions

Only the latest version on the default branch, `main`, is fixed, so always take the tools from there.

## How the tools use the network and your data

- `code/arabic_cards.py`: downloads its font from Google Fonts and sends it the letters of the picture's text,
  unless you give it `--font ''`. To draw the stats card or the activity graph it reads a GitHub token from the `GITHUB_TOKEN` variable or from the
  `gh auth token` command, and sends it only to `api.github.com`. It does not save or print it.
- `code/typing_svg.py`: downloads the font you choose from Google Fonts, and sends it the letters of the text you put
  in the picture.
- `code/ornaments.py`: with `--title`, downloads the Amiri font from Google Fonts and sends it the letters of the
  title.
- `code/check_arabic_md.py`: reads the files and folders you name and does not change them. With `--fix` it repairs the
  Markdown files among them in place, and writes to no others. It does not use the network.
- `code/page_audit.js`: in `web` mode it reads the open page and does not change it. In `phone` mode it changes the
  open page in your browser to copy the phone app, until you reload it, and saves nothing. In both modes it sends
  nothing from the page anywhere.
- `action.yml`: runs the checker in your repo on GitHub's machines. It reads the files you name and writes its findings to
  the run's log. It changes no file and needs no token, and the read permission `contents: read` is enough. `@main` always takes the
  latest version. For a version that never changes, write a full commit SHA in place of `main`.
- The other tools do not use the network.

## What counts as a vulnerability

- A tool that sends your data or token anywhere other than the place named above, or saves or prints it.
- A tool that writes or deletes a file anywhere other than where you asked, or runs a command taken from text it reads.
- `page_audit.js` sending anything from the page, changing it in `web` mode, or leaving a `phone`-mode change after
  a reload.
- An example in the guide or a template that teaches an unsafe way, such as a command that downloads a program from an
  untrusted source and then runs it.

## Reporting a vulnerability

Open an issue whose title starts with "Security" (or «الأمان»), and give the file, the line, what happens and how to repeat it. If
the details could do harm if published before the fix, write only the file name in the issue and that it has a
vulnerability, without the details. The maintainer then opens a private page on GitHub and adds you to it, so you can
continue the conversation away from the public.

We credit you by name in the notes of the release that has the fix, unless you ask us not to.

## Before you paste a script into the browser

Take `page_audit.js` only from this repo, and read it before you paste it. Do not paste into the browser console a
script that someone sent you in this guide's name: what you paste there runs as your account signed in on that page.
