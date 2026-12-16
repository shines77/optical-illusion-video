# Optical Illusion Video

[![Release](https://img.shields.io/github/v/release/shines77/optical-illusion-video?label=release&color=111111)](https://github.com/shines77/optical-illusion-video/releases/latest) [![Stars](https://img.shields.io/github/stars/shines77/optical-illusion-video?style=flat&color=111111)](https://github.com/shines77/optical-illusion-video/stargazers)  [![License](https://img.shields.io/badge/license-MIT-111111)](LICENSE)<br>

| [简体中文](README.md) | [繁體中文](README.zh-TW.md) | [English](README.en.md) | [Français](README.fr.md) | [Español](README.es.md) | [Deutsch](README.de.md) | [Русский](README.ru.md) | [Ελληνικά](README.el.md) | العربية | [日本語](README.ja.md) | [한국어](README.ko.md) | [Tiếng Việt](README.vi.md) |

**يركض الكلب ويختفي بمجرد إيقاف الفيديو مؤقتًا.** تتيح مهارة Optical Illusion Video لوكلاء الذكاء الاصطناعي إنشاء خدع بصرية تعتمد على الحركة الظاهرية وانعكاس الدوران والمنظور والألوان والأنماط. تحمل النسختان اللغويتان رقم الإصدار `1.0.0`.

**[شغّل فيديو الكلب الأصلي ثم أوقفه مؤقتًا](examples/GPT-6.3-Astra-running-dog.mp4)**

في محاكاتنا تتبع الخطوط الملونة عظام الكلب بينما تتحرك الخلفية إلى اليسار. تتشابه ألوان الخطوط وأحجامها وكثافتها في الطبقتين. تكشف الحركة المشتركة للخطوط شكل الكلب وتختفي هذه الإشارة البصرية عند التوقف.

## البدء السريع

[简体中文 · optical-illusion-video](skills/optical-illusion-video/SKILL.md) · [English · optical-illusion-video-en](skills/optical-illusion-video-en/SKILL.md)

اختر حزمة لغة واحدة. اطلب من الوكيل قراءة ملف `SKILL.md` الخاص بها أو انسخ مجلد المهارة كاملًا إلى مجلد المهارات في التطبيق، مثل `~/.codex/skills/` في Codex. احتفظ بالبرامج النصية والمراجع والأمثلة معًا.

تستخدم النسختان [الفيديو المرجعي](skills/optical-illusion-video-en/examples/running-dog.md) نفسه في مجلد `examples/` ضمن مساحة العمل. يتحقق البرنامج من الحجم وبصمة SHA-256 عند أول استخدام. تعمل النسخة الكاملة من المستودع دون اتصال. إذا غاب الملف، يحاول البرنامج تنزيل الملف الأصلي دون تسجيل الدخول. يبدأ بموقع Gitee للطلبات بالصينية المبسطة وبموقع GitHub لسائر الطلبات، ثم يجرب الموقع الآخر عند الفشل. لا يتحقق البرنامج من توفّر curl إلا بعد فشل ثلاث محاولات للتنزيل باستخدام Python. إذا لم يكن curl متاحًا، يحاول البرنامج تثبيته، ثم يعيد محاولة التنزيل من الموقعين باستخدام curl بالترتيب نفسه. إذا ظلّ التنزيل متعذّرًا، يقدّم الوكيل رابطًا لمجلد `examples/` في كلّ من المستودعين ويحدّد مسار حفظ الملف. افتح أيًّا من المجلدين واختر `GPT-6.3-Astra-running-dog.mp4` لتنزيل الفيديو.

يمكنك أيضًا أن تطلب من الوكيل تثبيت المهارة.

```text
ثبّت المهارة المتاحة على https://github.com/shines77/optical-illusion-video/tree/master/skills/optical-illusion-video-en في المستودع أو مساحة العمل الحالية.
```

جرّب الطلب التالي في جلسة تدعم المهارات.

```text
$optical-illusion-video-en
أنشئ فيديو MP4 مدته 15 ثانية لحصان يعدو بنسبة عرض إلى ارتفاع 1:1 وبدقة 1080x1080 وبمعدل 60 إطارًا في الثانية.
```

يمكنك إدخال اسم المهارة فقط. سيسألك الوكيل عن **التأثير والحركة وإعدادات الفيديو وأدوات توليد الصور ومن سيتولى إعداد الموسيقى**، ويعرض الفيديو المرجعي والخيارات ثم يؤكد معك العنوان والإصدار. يمكنك اختيار MCP أو مهارة أخرى أو الاستغناء عن توليد الصور. لمراجعة الحركة أضف «اعرض عليّ لوحة وضعيات الهيكل العظمي أولًا وانتظر موافقتي قبل التصيير».

## أبعاد الفيديو والموسيقى عند النشر

لنشر هذا النوع من الخدع البصرية على منصات يتصفحها الجمهور غالبًا بالهاتف مثل X (تويتر، x.com) وDouyin وTikTok وXiaohongshu، نوصي بإطار مربّع **1:1**. حتى على الحاسوب، يظل عرض عمود القراءة في X محدودًا، فيظهر الحيوان بحجم أكبر داخل الإطار المربّع. إذا كان جمهورك يشاهد الفيديو أساسًا على الحاسوب، كما في Bilibili (bilibili.com)، فنوصي بإطار أفقي **16:9**.

إذا تولّى الوكيل تأليف الموسيقى، فسيتيح لك الاستماع إلى كل مقطوعة كاملة قبل إضافتها إلى الفيديو بعد موافقتك عليها. يمكنك أيضًا طلب فيديو بلا مسار صوتي وإضافة الموسيقى بنفسك.

AAC · [كلب يركض](examples/vanishing-dog-square-v1.aac) · [حصان يعدو](examples/vanishing-gallop-square-v1.aac) · [دليل الموسيقى](skills/optical-illusion-video-en/references/bgm.md)

استخدم `--asset bgm` للحصول على ملفّي AAC وفق [دليل التنزيل](skills/optical-illusion-video-en/examples/running-dog.md). إذا أعدّ الوكيل الموسيقى، فأضف `--with-audio` إلى الفحص الأولي للتحقق من توفر مُرمّز AAC. رقم v1 للعينات مستقل عن إصدارات الفيديو.

اختر موسيقى خلفية (BGM) مرحة ذات إيقاع واضح. زامن النبضات القوية مع لحظات ملامسة أقدام الكلب أو حوافر الحصان للأرض، وحافظ على استمرارية الإيقاع عند تكرار الفيديو.

## من الهيكل العظمي إلى الفيديو

يستخدم [الكلب v5](skills/optical-illusion-video-en/references/running-dog.md) هيكل v4 مع ضربات فرشاة مائلة الأطراف. يمتلك [الحصان v5](skills/optical-illusion-video-en/references/gallop-v5.md) نقوشًا مستقلة لكل جزء من أجزائه الـ 38. تحجب القوائم القريبة الكتف والورك. تُختار لكل حافر رقعة ثابتة من النقش حسب إزاحته بالنسبة إلى الخلفية أثناء الارتكاز. يمكن إعادة إنتاج المثالين والتحقق من كل منهما على حدة.

يتكرر الفيديو بسلاسة افتراضيًا. إذا تعارضت السرعة مع المدة، يعرض الوكيل مددًا بديلة وتغييرات في السرعة لتختار منها. تُستخدم [لوحة وضعيات الكلب v4](skills/optical-illusion-video-en/examples/vanishing-dog-v4/rig-board.png) أيضًا في v5. تستغرق خمس دورات، كل منها 180 إطارًا، 15 ثانية. لكل جزء من الأجزاء الـ 31 نقش مستقل، ويقتصر التنعيم على الحواف. افحص المحيط الخارجي والتداخل الداخلي والفواصل عند الإيقاف المؤقت والانتقال بين النهاية والبداية بعد فك الترميز كلًّا على حدة.

في مثال الحصان يثبت الإصدار v3 الخطوط في الإحداثيات المحلية لكل عظمة. يضيف v4 أطوالًا ثابتة للعظام وحركيات عكسية وقيودًا لتلامس الحوافر مع الأرض. تستخدم اللوحة والتصيير الدالة نفسها لحساب الوضعيات. يشير الفيروزي إلى الجانب القريب والبرتقالي إلى البعيد والأبيض إلى العمود الفقري والذيل. راجع الدورة كاملة ثم اربط النقوش بالعظام واختبر مقطعًا قصيرًا وتحقق من الفيديو النهائي.

[الهيكل العظمي والنقوش المحلية في v3](skills/optical-illusion-video-en/references/skeletal-animation.md) · [لوحة الوضعيات وتلامس الحوافر في v4](skills/optical-illusion-video-en/references/gallop-v4.md)

![لوحة وضعيات الحصان v5 وترتيب الطبقات](skills/optical-illusion-video-en/examples/vanishing-gallop-v5/rig-board.png)

يتطلب الإنتاج Python 3.10 أو أحدث وNumPy وOpenCV وFFmpeg وffprobe وlibx264. شغّل الأمرين من جذر المستودع لفحص المتطلبات ومعرفة رقم الإصدار التالي دون كتابة ملفات. احذف `--check-only` لمحاولة تثبيت المكونات الناقصة.

```sh
python -B skills/optical-illusion-video-en/scripts/preflight.py --check-only
python -B skills/optical-illusion-video-en/scripts/version.py vanishing-dog
```

## ملفات الإخراج والإصدارات

يعرض [فهرس المشاريع](output/README.md) روابط الطلبات والإعدادات والأوامر لكل إصدار من [الحصان](output/vanishing-gallop/README.md) و[الكلب](output/vanishing-dog/README.md). شغّل البرامج المحفوظة لإعادة إنتاج إصدار سابق أو عدّل الطلب واختر رقمًا جديدًا. يشرح [الإصدار الثاني من طلب المشروع](docs/reverse-prompt.md#v2) الخطوات من لوحة الوضعيات إلى المهارتين بالصينية والإنجليزية، مع الاحتفاظ بالطلب الأول.

يحفظ Git الفهرس وملفات README والشيفرة المصدرية لكل إصدار والمعلمات اللازمة ولوحات الوضعيات المختارة. تبقى الفيديوهات ونسخ الاختبار وذاكرة التخزين المؤقت والمواد القابلة لإعادة الإنشاء محليًا. بعد استنساخ المستودع يُحدَّد الرقم التالي من `source/vN/`. عند متابعة العمل على لوحة معتمدة احتفظ برقمها.

```text
output/
├── README.md
└── vanishing-dog/
    ├── README.md
    ├── source/v1/
    ├── analysis/v1/rig-board.png
    ├── assets/v1/                 (عند الحاجة)
    └── vanishing-dog-v1.mp4       (فيديو محلي)
```

## مستودعات المشروع

- `GitHub` [https://github.com/shines77/optical-illusion-video](https://github.com/shines77/optical-illusion-video)
- `Gitee` [https://gitee.com/shines77/optical-illusion-video](https://gitee.com/shines77/optical-illusion-video)

## الترخيص

يتيح [shines77](mailto:gz_shines@msn.com) الشيفرة والوثائق بموجب [ترخيص MIT](LICENSE). يخضع ملفّا AAC لترخيص [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). يحتفظ صاحب الحقوق الأصلي بجميع حقوق فيديو MP4 المرجعي، ولا يمنح المشروع ترخيصًا إضافيًا له.

[حقوق الوسائط](examples/README.md) · [سجل التغييرات](CHANGELOG.md)
