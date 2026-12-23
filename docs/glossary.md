<div dir="rtl">

# مسرد المصطلحات

&rlm;[English](#glossary) · [الدليل](ar/guide.md) · [المساهمة](../CONTRIBUTING.md)

لكل مصطلح إنجليزي في هذا الدليل كلمة عربية واحدة. هذا الجدول يجمعها: المصطلح الإنجليزي، والكلمة المقترحة، ومعناها، والكلمات الأخرى التي رأيناها، ومصادرها، وحالها. فإن عرفت كلمة أصح أو مصدرًا أوثق، [فافتح مشكلة «مصطلح»](https://github.com/alequab/al-arabiya-arabic-on-github/issues/new?template=term.yml) واذكر المصطلح والكلمة التي تقترحها ومصدرها.

### الحال

- ✔ معتمد: مصدر واحد على الأقل يوافقه، وهو مستعمل في الدليل كله.
- ○ مستعمل: لم نجد له مصدرًا بعد، ولا خلاف عليه.
- ✎ اختير بدل كلمة أخرى: الكلمات الأخرى في صفه لا تُستعمل.
- ؟ يحتاج إلى اختيار: فيه أكثر من كلمة، ورأيك هنا يفيد.

### المصادر

- **و**: [Wikipedia العربية](https://ar.wikipedia.org)، عنوان المقالة المقابلة للمقالة الإنجليزية (2026-11-28).
- **ف**: [واجهة Forgejo العربية](https://codeberg.org/forgejo/forgejo/src/branch/forgejo/options/locale/locale_ar.ini)، وهو برنامج منصة مثل GitHub، وواجهته مترجمة إلى العربية.
- **د**: [صفحة Git في ويكي Debian العربية](https://wiki.debian.org/ar/git).
- **ش**: كتب التراث في المكتبة الشاملة.
- **ح**: [دروس Git في أكاديمية حسوب](https://academy.hsoub.com/programming/workflow/git/)، أكبر موقع عربي لتعليم البرمجة.
- **ت**: [بحث مصطلحات Microsoft](https://learn.microsoft.com/globalization/reference/microsoft-terminology)، المسرد الرسمي لمنتجات Microsoft ومنها GitHub.
- **ر**: [مسرد WordPress العربي](https://translate.wordpress.org/locale/ar/default/glossary/)، وترجمة LibreOffice العربية.
- **ي**: [معجم يسمو](https://www.noureddin.dev/ysmu) من مجتمع أسس، يذكر سبب اختيار كل كلمة، بترخيص CC0 (2026-12-02). والكلمات التي لم يُتفق عليها بعد فيه توسم بـ«مرشح» أو «تجريبي».
- **ج**: [دليل المصطلحات](https://www.noureddin.dev/progit2/D-terms.html) في الترجمة العربية لكتاب Pro Git «احترف جت» (2026-12-10)، وتشرح [ملاحقه](https://www.noureddin.dev/progit2/E-arabic-reference.html) سبب اختيار بعض الكلمات. والأسماء فيه بالعربية، ومنها «جت» و«جت‌هب»، أما هنا فنكتبها باللاتينية.
- **س**: [دليل الأسلوب في Wikipedia العربية](https://ar.wikipedia.org/wiki/ويكيبيديا:دليل_الأسلوب) و[صفحة اللغة منه](https://ar.wikipedia.org/wiki/ويكيبيديا:دليل_الأسلوب/اللغة).
- **ص**: [معاجم منصة سِوار](https://siwar.ksaa.gov.sa) من مجمع الملك سلمان العالمي للغة العربية (2026-12-02)، وأكثرها معاجم عامة، فلم نأخذ منها إلا ما وافق المعنى هنا.
- **ع**: [المعجم الموحد للمصطلحات](https://siwar.ksaa.gov.sa) من مجامع اللغة العربية، بحثنا فيه بواجهة سِوار البرمجية (2026-12-18). كلمات الحاسوب فيه قليلة، فلم نأخذ منه إلا ما وافق المعنى هنا.
- **م**: هذا المستودع، وعدد مرات الاستعمال فيه يوم كُتب المسرد (×).

## 1. مصطلحات GitHub وGit

| الإنجليزي | المقترح | المعنى | كلمات أخرى | المصدر | الحال |
|---|---|---|---|---|---|
| repository | المستودع | مجلد المشروع على GitHub بملفاته وتاريخه | | و، ف، د، ح، ت، ي، ص، ج | ✔ |
| README | الملف التمهيدي | الملف الذي يُعرض أولًا في صفحة المستودع | اقرأني (و)، README بحروفه (ف)، ملف README (ح) | م ×9 | ✎ |
| commit | الإيداع | حفظ مجموعة تغييرات في تاريخ المستودع مع رسالة تصفها | الالتزام (م ×11)، التضمين (و)، الحفظ (د؛ وMicrosoft يقول «التثبيت» بمعنى قواعد البيانات) | ف، ح، ي، ج | ✎ |
| pull request | طلب السحب | طلب ضم تغييرات فرع إلى فرع آخر بعد مراجعتها | طلب الجذب (ج، لأن «السحب» فيه مقابل [check out](https://www.noureddin.dev/progit2/terms_commit_checkout.html))، طلب الدمج (ف، ج، م ×8) | ت، ح، ف | ✎ |
| merge | الدمج | ضم تغييرات فرع إلى فرع آخر | | ف، د، ح، ص، ج | ✔ |
| push | الدفع | إرسال الإيداعات من جهازك إلى المستودع على GitHub | | ح، ت، د، ص، ج | ✔ |
| fork | الاشتقاق | نسخة من مستودع غيرك في حسابك، تعمل عليها ثم تقترح تغييراتك | نسخة المستودع (ت)، التفرع، الشوكة | ف، ح، ج | ✔ |
| clone | الاستنساخ | نسخ المستودع كله إلى جهازك | | ف، ح، د، ي، ص، ج | ✔ |
| issue | المشكلة | صفحة يُبلَّغ فيها عن خطأ أو يُقترح فيها شيء. وما تجده أداة الفحص يُسمى «الأخطاء» حتى لا يُخلط بها | البلاغ (م ×15)، المسألة (ف، ج)، القضية (ح) | ح، ج | ✎ |
| release | الإصدار | نسخة منشورة من المشروع بملاحظاتها وملفاتها | | و، ف، د، ح، ر، ص، ج | ✔ |
| version | رقم الإصدار | الرقم الذي يميز كل إصدار، مثل 1.2.0 | رقم النسخة (م ×3؛ وWordPress يقول «نسخة»، وكذلك ج) | و، د، ف | ✎ |
| release notes | ملاحظات الإصدار | ما تغيّر في الإصدار، تحت عنوانه | | م | ○ |
| tag | وسم الإصدار | اسم ثابت يُعلَّق على إيداع بعينه، مثل v1.2.0. وتُذكر كلمة «الإصدار» معه دائمًا حتى لا يُخلط بوسم HTML | | ف، د، ر، ج | ✔ |
| label | التصنيف | كلمة ملونة تُعلَّق على المشكلة أو طلب السحب | | ف | ✔ |
| topics | المواضيع | كلمات تصف المستودع وتظهر في صفحته | | ف | ✔ |
| branch | الفرع | خط عمل مستقل داخل المستودع | الإصدار الفرعي (ت) | ف، د، ح، ص، ج | ✔ |
| default branch | الفرع الافتراضي | الفرع الذي يُعرض أولًا ويُدمج فيه العمل | الفرع الأساسي (م ×1) | ف | ✎ |
| discussions | النقاشات | قسم للأسئلة والحوار خارج المشكلات | | م | ○ |
| poll | الاستطلاع | سؤال بخيارات يصوّت عليها الناس في النقاشات | استبيان الرأي (ع) | ع، م | ✔ |
| wiki | الويكي | صفحات توثيق يحررها أصحاب المستودع | الموسوعة (ف) | و، ح | ✔ |
| stars | النجوم | علامة إعجاب الناس بالمستودع | | ف | ✔ |
| contributions | المساهمات | ما قدّمه الشخص من إيداعات ومشكلات وغيرها | | ف، ي (تجريبي)، ج | ✔ |
| About | وصف المستودع | النص القصير في أعلى صفحة المستودع | نبذة (قسم في الملف التمهيدي، م ×3) | ف | ✔ |
| license | الترخيص | شروط استعمال المشروع ونسخه | الرخصة (و، ي، ص، ج، ع، م ×1) | ف، ص، م ×21 | ✎ |
| security policy | سياسة الأمان | ملف يشرح كيف يُبلَّغ عن ثغرة أمنية في المستودع | | الأمان (ف) | ○ |
| vulnerability | الثغرة الأمنية | خلل يسمح بالإضرار بمن يستعمل الأداة أو ببياناته | | م | ○ |
| code of conduct | قواعد السلوك | ما يُطلب ويُرفض من السلوك في مساحات المستودع | القواعد السلوكية (ص)، ميثاق السلوك (ع) | م | ○ |
| maintainer | القائم على المشروع | من يدير المستودع ويراجع ما يصل إليه | المشرف (ف، ج) | ج، م | ✔ |
| contributor | المساهم | من شارك في المستودع بإيداع أو مشكلة أو غيرهما | | ف | ✔ |
| harassment | المضايقة | إيذاء شخص بالكلام أو الملاحقة، في العلن أو في الخاص | التحرش (ص) | م | ○ |

## 2. التنسيق في Markdown

| الإنجليزي | المقترح | المعنى | كلمات أخرى | المصدر | الحال |
|---|---|---|---|---|---|
| Markdown | Markdown | لغة تنسيق النصوص التي يكتب بها GitHub، وتُكتب بحروفها اللاتينية كسائر أسماء المنتجات | ماركداون (و، م ×13) | | ✎ |
| code | الشيفرة | النص البرمجي | الكود (ف، م ×2)، التعليمات البرمجية | ح، م ×17 | ✎ |
| script | البرنامج النصي | برنامج قصير يُشغَّل بأمر | سكربت (م ×1، وحسوب يكتب «السكربتات»)، البُريمج (ج) | | ✎ |
| code block | كتلة الشيفرة | شيفرة في سطور مستقلة بين ثلاث علامات &lrm;`` ` ``&lrm; | | م ×9 | ○ |
| HTML tag | الوسم | مثل &lrm;`<div>`&lrm; و&lrm;`<img>`&lrm; | | و، ح | ✔ |
| HTML attribute | الخاصية | ما يُكتب داخل الوسم، مثل &lrm;`dir="rtl"`&lrm; | الوسم (م ×2، خطأ)، الصفة، السمة (ي) | و، ح | ✎ |
| element | العنصر | الوسم مع ما بداخله | | و، ص | ✔ |
| heading | العنوان | سطر يبدأ بعلامة &lrm;`#`&lrm; | رأس الموضوع (ص)، الاستهلال (ع) | ع، م | ✔ |
| paragraph | الفقرة | | | و، ص، ع | ✔ |
| list / list item | القائمة / البند | | اللائحة (ع) | ع (القائمة)، م | ✔ |
| footnote | الحاشية | تعليق في أسفل الصفحة تشير إليه علامة في النص | الحاشية السفلية (ر)، التعقيبة (و)، الهامش (ص، ع، وهو حاشية الجانب لا الأسفل) | ش، ر | ✔ |
| alert | التنبيه | صندوق ملون مثل &lrm;`[!NOTE]`&lrm; | الإنذار (ي، للأمر الخطير) | ي، ص | ✔ |
| quote | الاقتباس | سطر يبدأ بعلامة &lrm;`>`&lrm; | | ص، ع، م | ✔ |
| table | الجدول | | | و، ص، ع | ✔ |
| link | الرابط | | الرابط التشعبي، الوصلة الترابطية (و)، الوصلة (ي، في أنظمة الملفات) | و، ي (مرشح)، ص | ✔ |
| image | الصورة | | | و، ص | ✔ |
| alt text | الوصف البديل | النص الذي يظهر مكان الصورة وتقرؤه قارئات الشاشة | النص البديل | م ×7 | ○ |
| emoji | الرموز التعبيرية | | إيموجي (و) | ص، م | ✔ |
| bold / italic | عريض / مائل | | | و (مائل) | ✔ |
| strikethrough / underline | الشطب / التسطير | خط على النص / خط تحته | الشخط (و) | م | ○ |
| superscript / subscript | النص المرتفع والمنخفض | نص صغير فوق السطر أو تحته | الرفع والخفض (م، ويُخلط برفع الملفات)، الدليل العلوي والسفلي (ع، في الرياضيات) | و | ✎ |
| math | المعادلة | | | م | ○ |
| diagram | المخطط | | الرسم البياني (ع) | ع، م | ✔ |
| Mermaid | Mermaid | أداة ترسم المخططات من نص | ميرميد (م ×2) | | ✎ |

## 3. النص والاتجاه

| الإنجليزي | المقترح | المعنى | كلمات أخرى | المصدر | الحال |
|---|---|---|---|---|---|
| direction | الاتجاه | من اليمين إلى اليسار أو العكس | | و، ص | ✔ |
| bidirectional text | النص ثنائي الاتجاه | نص يجمع العربية والإنجليزية | | و | ✔ |
| RLM / LRM | علامة اليمين / علامة اليسار | حرفان خفيان يحددان اتجاه ما حولهما | | | ○ |
| isolate (RLI … PDI) | العزل | حرفان خفيان يجعلان ما بينهما قطعة بلا أثر على ما حولها | | | ○ |
| no-break space | المسافة التي لا تنكسر | مسافة لا يقطع السطر عندها | الحيز غير المقطوع (و) | م | ؟ |
| diacritics | التشكيل | العلامات فوق الحروف وتحتها، ومنها الحركات | الحركات (و، للفتحة والضمة والكسرة وأخواتها) | و، س | ✔ |
| tatweel / kashida | التطويل / الكشيدة | التطويل: الحرف «ـ». الكشيدة: مد الحروف لضبط السطر. وهما شيء واحد في الأصل | | و | ✔ |
| Arabic-Indic digits | الأرقام المشرقية | ٠١٢٣، وهي و0123 كلتاهما عربية | الأرقام العربية المشرقية (و، س)، الأرقام الهندية (س، م) | [رأي في مجتمع أسس](https://discourse.aosus.org/t/topic/5616/2) | ✎ |
| Western digits | الأرقام المغربية | 0123، نسبةً إلى المغرب العربي لا إلى الغرب | الأرقام العربية المغربية (س)، الأرقام الغربية (م) | [رأي في مجتمع أسس](https://discourse.aosus.org/t/topic/5616/2) | ✎ |
| punctuation | علامات الترقيم | ، ؛ ؟ | | و، س، ص، ع | ✔ |
| font | الخط | شكل الحروف، مثل Amiri | البنط، الطابع المحرفي (و)، الفونت (ص) | ي (مرشح)، م | ✔ |
| Latin letters | الحروف اللاتينية | | | ص، م | ✔ |

## 4. الأماكن والأدوات

| الإنجليزي | المقترح | المعنى | كلمات أخرى | المصدر | الحال |
|---|---|---|---|---|---|
| phone app | تطبيق الهاتف | تطبيق GitHub على الهاتف | التطبيق المحمول (و) | م ×23 | ○ |
| website | الموقع | موقع github.com في المتصفح | الموقع الإلكتروني (ص، ع) | ص، م | ✔ |
| browser | المتصفح | | متصفح الويب (و)، المستعرض (ص) | و | ✔ |
| dark mode / light mode | الوضع الداكن / الوضع الفاتح | | | و | ✔ |
| GitHub Action | الإجراء | خطوة جاهزة يشغّلها GitHub في مستودعك آليًّا، كفحص الملفات مع كل طلب سحب | | ف | ✔ |
| checker / linter | أداة الفحص | أداة تجد الأخطاء في الملفات | لنت (و) | م | ○ |
| test | الاختبار | تجربة تثبت أن القاعدة تعمل | فحص البرمجيات (و) | ص، ع، م | ✔ |
| upload / download | الرفع / التنزيل | | | و، ف، ر، ي (تجريبي) | ✔ |
| load (a picture) | التحميل | أن يجلب الموقع أو التطبيق الصورة ويعرضها | | ي (تجريبي)، م | ✔ |
| file / folder | الملف / المجلد | | | و، ف، ي، ع (الملف) | ✔ |
| table of contents | المحتويات | | جدول المحتويات (و)، فهرس المحتويات (ع) | و | ✔ |
| logo | الشعار | | | ي، ص، ع، م | ✔ |
| banner | اللافتة | صورة عريضة في أعلى الملف التمهيدي | الشعار (م، ويُخلط بشعار المشروع)، البنر، اليافطة (ص) | ي (مرشح) | ✎ |
| badge / card | الشارة / البطاقة | صورة صغيرة فيها اسم وقيمة / صورة فيها أرقام الحساب | | ي، ع (الشارة)، م | ○ |

## 5. الطراز التراثي

| الإنجليزي | المقترح | المعنى | كلمات أخرى | المصدر | الحال |
|---|---|---|---|---|---|
| Kufic / Naskh / Ruq'ah / Nastaliq | الخط الكوفي / خط النسخ / خط الرقعة / النستعليق | يُقال «خط النسخ» لا «النسخ» وحدها، حتى لا تُفهم بمعنى النُّسَخ | | و | ✔ |
| verse halves | الصدر والعجز | شطرا بيت الشعر | | ش | ✔ |
| abjad numbering | حروف أبجد | العد بالحروف: أ ب ج د | | ش | ✔ |
| NOTE / TIP (heritage names) | فائدة / لطيفة | | | ش | ✔ |
| IMPORTANT / WARNING / CAUTION (heritage names) | قاعدة / تنبيه / تحذير | «تنبيه» اسم تراثي لتنبيه WARNING، أما الميزة كلها فتُكتب «تنبيهات GitHub» فيُعرف المقصود من السياق | الإنذار (ع) | ش (تنبيه)، ع (تحذير) | ✔ |
| shamsa | الشمسة | زخرفة مستديرة كالشمس في أول المخطوط | | | ○ |
| cartouche | لوحة العنوان | إطار مزخرف فيه اسم الكتاب | العنوان (م، ويُخلط بعنوان الفقرة)، الخرطوش (ص) | | ؟ |
| interlace | الضفيرة | شريطان متداخلان حول الصفحة | التشابك (و) | | ؟ |
| arabesque | الرقش | غصن ملتف بأوراقه | الزخرفة العربية (و)، الأرابيسك (ص) | ص، ع («الرقش العربي»، في الآثار والتاريخ) | ✔ |
| arcade | القناطر | صف من العقود المدببة | | | ○ |

البحث في [منصة](https://terms.ksaa.gov.sa) المعجم الموحد يحتاج إلى حساب، فبحثنا فيه بواجهة سِوار البرمجية (المصدر **ع**). وكلمات Git وGitHub ليست فيه، فأكثر ما وجدناه لكلمات التنسيق والكتابة. ومعجم يسمو وحده يذكر سبب اختيار كل كلمة، وترجمة Pro Git تذكر سبب بعضها. أما دليل Microsoft للأسلوب العربي فقواعده الآن في [الكتابة نفسها](ar/guide.md#الكتابة-نفسها). فإن كان لديك مصدر آخر، فافتح مشكلة واذكر فيها ما يقدّمه.

ولمصطلحات معالج الرسوميات والذاكرة والذكاء الاصطناعي ونماذج اللغة: [مسرد العتاد والذكاء الاصطناعي](glossary-hardware.md).

السابق: [الطراز التراثي](ar/heritage.md) · [الدليل](ar/guide.md) · التالي: [مسرد العتاد والذكاء الاصطناعي](glossary-hardware.md)

</div>

---

# Glossary

[العربية](#مسرد-المصطلحات) · [Guide](en/guide.md) · [Contributing](../CONTRIBUTING.md)

Each English term in this guide gets one Arabic word. The table above lists them: the English term, the proposed
Arabic word, its meaning (in Arabic), other words we have seen, the sources, and a status. If you know a better word
or a stronger source, [open a "Term" issue](https://github.com/alequab/al-arabiya-arabic-on-github/issues/new?template=term.yml)
with the term, your word and where it comes from.

Status: ✔ agreed (at least one source, used throughout) · ○ in use, no source found yet · ✎ chosen over another word: the
other words in its row are not used · ؟ needs a choice: your opinion helps here.

Sources: و Arabic Wikipedia (the title of the article linked to the English one, 2026-11-28) · ف the
[Forgejo Arabic interface](https://codeberg.org/forgejo/forgejo/src/branch/forgejo/options/locale/locale_ar.ini) (a
GitHub-like forge) · د the [Arabic Debian wiki page on Git](https://wiki.debian.org/ar/git) · ش classical books in the
Shamela library · ح [Hsoub Academy's Git lessons](https://academy.hsoub.com/programming/workflow/git/) (the largest Arabic site for
learning programming) · ت
[Microsoft Terminology Search](https://learn.microsoft.com/globalization/reference/microsoft-terminology) (official,
covers GitHub) · ر the [WordPress Arabic glossary](https://translate.wordpress.org/locale/ar/default/glossary/) and
LibreOffice's Arabic translation · ي [Ysmu](https://www.noureddin.dev/ysmu) from the Aosus community, which gives the reason for
each word (CC0, 2026-12-02; "مرشح" candidate and "تجريبي" experimental mark words not yet agreed) · س Arabic
Wikipedia's [style guide](https://ar.wikipedia.org/wiki/ويكيبيديا:دليل_الأسلوب) and its
[language page](https://ar.wikipedia.org/wiki/ويكيبيديا:دليل_الأسلوب/اللغة) · ص the
[Siwar dictionaries](https://siwar.ksaa.gov.sa) of the King Salman Global Academy for the Arabic Language
(2026-12-02; mostly general dictionaries, so only matches with the sense meant here are listed) · ج the
[term list](https://www.noureddin.dev/progit2/D-terms.html) of the Arabic translation of the Pro Git book (2026-12-10), whose
[appendix](https://www.noureddin.dev/progit2/E-arabic-reference.html) gives the reason for some words; it writes Git and GitHub
in Arabic letters, we keep them in Latin · ع the unified term dictionary of the Arabic language academies, searched through the
[Siwar](https://siwar.ksaa.gov.sa) API (2026-12-18; few computing terms, so only matches with the sense meant here) · م this repo, with the number of uses when the glossary was written (×).

The unified dictionary's own [platform](https://terms.ksaa.gov.sa) needs an account to search, so we searched it
through the Siwar API (source ع). It has no Git or GitHub words; most matches are for formatting and writing terms. Only Ysmu says why it chose
each word; the Pro Git translation does so for some. Microsoft's Arabic style guide is now in [The writing itself](en/guide.md#the-writing-itself). If you have
another source, say what it gives in an issue.

For graphics processor, memory, AI and language model terms, see the [hardware and AI glossary](glossary-hardware.md#hardware-and-ai-glossary).

Previous: [Heritage style](en/heritage.md) · [Guide](en/guide.md) · Next: [Hardware and AI glossary](glossary-hardware.md#hardware-and-ai-glossary)
