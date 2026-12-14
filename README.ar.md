# Optical Illusion Video

[![Release](https://img.shields.io/github/v/release/shines77/optical-illusion-videos-releases?label=release&color=111111)](https://github.com/shines77/optical-illusion-videos-releases/releases/latest) [![Stars](https://img.shields.io/github/stars/shines77/optical-illusion-videos?style=flat&color=111111)](https://github.com/shines77/optical-illusion-videos/stargazers)  [![License](https://img.shields.io/badge/license-MIT-111111)](LICENSE)<br>

| [简体中文](README.md) | [繁體中文](README.zh-TW.md) | [English](README.en.md) | [Français](README.fr.md) | [Español](README.es.md) | [Deutsch](README.de.md) | [Русский](README.ru.md) | [Ελληνικά](README.el.md) | العربية | [日本語](README.ja.md) | [한국어](README.ko.md) | [Tiếng Việt](README.vi.md) |

**يركض الكلب ويختفي بمجرد إيقاف الفيديو مؤقتًا.** تتيح مهارة Optical Illusion Video لوكلاء الذكاء الاصطناعي إنشاء خدع بصرية تعتمد على الحركة الظاهرية وانعكاس الدوران والمنظور والألوان والأنماط. تحمل النسختان اللغويتان رقم الإصدار `1.0.0`.

**[شغّل فيديو الكلب الأصلي ثم أوقفه مؤقتًا](skills/optical-illusion-video-en/examples/running-dog.mp4)**

في محاكاتنا تتبع الخطوط الملونة عظام الكلب بينما تتحرك الخلفية إلى اليسار. تتشابه ألوان الخطوط وأحجامها وكثافتها في الطبقتين. تكشف الحركة المشتركة للخطوط شكل الكلب وتختفي هذه الإشارة البصرية عند التوقف.

## البدء السريع

[简体中文 · optical-illusion-video](skills/optical-illusion-video/SKILL.md) · [English · optical-illusion-video-en](skills/optical-illusion-video-en/SKILL.md)

اختر حزمة لغة واحدة. اطلب من الوكيل قراءة ملف `SKILL.md` الخاص بها أو انسخ مجلد المهارة كاملًا إلى مجلد المهارات في التطبيق، مثل `~/.codex/skills/` في Codex. احتفظ بالبرامج النصية والمراجع والأمثلة معًا.

يمكنك أيضًا أن تطلب من الوكيل تثبيت المهارة.

```text
ثبّت المهارة المتاحة على https://github.com/shines77/optical-illusion-video/tree/master/skills/optical-illusion-video-en في المستودع أو مساحة العمل الحالية.
```

جرّب الطلب التالي في جلسة تدعم المهارات.

```text
$optical-illusion-video-en
أنشئ فيديو MP4 مدته 15 ثانية بنسبة عرض إلى ارتفاع 16:9 وبدقة 1080p وسرعة 60 إطارًا في الثانية لحصان يعدو.
```

يمكنك إدخال اسم المهارة فقط. سيسألك الوكيل عن **التأثير والحركة وإعدادات الفيديو وأدوات توليد الصور**، ويعرض الفيديو المرجعي والخيارات ثم يؤكد معك العنوان والإصدار. يمكنك اختيار MCP أو مهارة أخرى أو الاستغناء عن توليد الصور. لمراجعة الحركة أضف «اعرض عليّ لوحة وضعيات الهيكل العظمي أولًا وانتظر موافقتي قبل التصيير».

## من الهيكل العظمي إلى الفيديو

في مثال الحصان يثبت الإصدار v3 الخطوط في الإحداثيات المحلية لكل عظمة. يضيف v4 أطوالًا ثابتة للعظام وحركيات عكسية وقيودًا لتلامس الحوافر مع الأرض. تستخدم اللوحة والتصيير الدالة نفسها لحساب الوضعيات. يشير الفيروزي إلى الجانب القريب والبرتقالي إلى البعيد والأبيض إلى العمود الفقري والذيل. راجع الدورة كاملة ثم اربط النقوش بالعظام واختبر مقطعًا قصيرًا وتحقق من الفيديو النهائي.

[الهيكل العظمي والنقوش المحلية في v3](skills/optical-illusion-video-en/references/skeletal-animation.md) · [لوحة الوضعيات وتلامس الحوافر في v4](skills/optical-illusion-video-en/references/gallop-v4.md)

![لوحة الوضعيات وتلامس الحوافر في v4](skills/optical-illusion-video-en/examples/vanishing-gallop-v4/rig-board.png)

يتطلب الإنتاج Python 3.10 أو أحدث وNumPy وOpenCV وFFmpeg وffprobe وlibx264. شغّل الأمرين من جذر المستودع لفحص المتطلبات ومعرفة رقم الإصدار التالي دون كتابة ملفات. احذف `--check-only` لمحاولة تثبيت المكونات الناقصة.

```sh
python -B skills/optical-illusion-video-en/scripts/preflight.py --check-only
python -B skills/optical-illusion-video-en/scripts/version.py vanishing-dog
```

## ملفات الإخراج والإصدارات

يُحفظ كل مشروع في `output/{video_title}/`. تُرتّب الموارد والبرامج النصية القابلة لإعادة التشغيل والتجارب ونتائج الفحص حسب الإصدار بدءًا من `v1`. يعرض المثال ملفات محلية. تبقى الفيديوهات الناتجة وسجل العمل خارج المستودع.

```text
output/vanishing-dog/
├── assets/v1/
├── source/v1/
├── analysis/v1/
└── vanishing-dog-v1.mp4
```

## مستودعات المشروع

- `GitHub` [https://github.com/shines77/optical-illusion-video](https://github.com/shines77/optical-illusion-video)
- `Gitee` [https://gitee.com/shines77/optical-illusion-video](https://gitee.com/shines77/optical-illusion-video)

## الترخيص

مشروع [shines77](mailto:gz_shines@msn.com) متاح بموجب [ترخيص MIT](LICENSE).
