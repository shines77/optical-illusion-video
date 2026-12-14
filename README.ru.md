# Optical Illusion Video

[![Release](https://img.shields.io/github/v/release/shines77/optical-illusion-videos-releases?label=release&color=111111)](https://github.com/shines77/optical-illusion-videos-releases/releases/latest) [![Stars](https://img.shields.io/github/stars/shines77/optical-illusion-videos?style=flat&color=111111)](https://github.com/shines77/optical-illusion-videos/stargazers)  [![License](https://img.shields.io/badge/license-MIT-111111)](LICENSE)<br>

| [简体中文](README.md) | [繁體中文](README.zh-TW.md) | [English](README.en.md) | [Français](README.fr.md) | [Español](README.es.md) | [Deutsch](README.de.md) | Русский | [Ελληνικά](README.el.md) | [العربية](README.ar.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Tiếng Việt](README.vi.md) |

**Бегущая собака исчезает, как только вы ставите видео на паузу.** Optical Illusion Video — навык для ИИ-агентов. Он позволяет создавать иллюзии кажущегося движения, обратного вращения, перспективы, цвета и узора, а также проявлять объекты в движении. Версия обоих языковых пакетов — `1.0.0`.

**[Посмотрите исходный ролик с собакой и нажмите паузу](skills/optical-illusion-video-en/examples/running-dog.mp4)**

В нашей версии цветные штрихи движутся вместе с костями скелета собаки, а фон смещается влево. У двух слоёв близки цвет, размер и плотность штрихов. Общее движение штрихов проявляет силуэт. На паузе эта подсказка исчезает.

## Быстрый старт

[简体中文 · optical-illusion-video](skills/optical-illusion-video/SKILL.md) · [English · optical-illusion-video-en](skills/optical-illusion-video-en/SKILL.md)

Выберите языковой пакет. Попросите агента прочитать файл `SKILL.md` или скопируйте всю папку навыка в каталог навыков приложения, например `~/.codex/skills/` для Codex. Сохраните скрипты, справочные материалы и примеры.

Можно также попросить агента установить навык.

```text
Установи навык из https://github.com/shines77/optical-illusion-video/tree/master/skills/optical-illusion-video-en в текущий репозиторий или рабочую область.
```

В сеансе с поддержкой навыков отправьте такой запрос.

```text
$optical-illusion-video-en
Создай 15-секундное видео MP4 в формате 16:9, 1080p, 60 кадров в секунду. Покажи лошадь, скачущую галопом.
```

Можно указать только имя навыка. Агент спросит об **эффекте и движении, параметрах видео и инструментах генерации изображений**, покажет исходный ролик и варианты, затем согласует название и версию. Можно использовать MCP, другой навык или обойтись без генерации изображений. Для проверки поз добавьте «Сначала покажи раскадровку скелета и дождись моего согласия на рендеринг».

## От скелета до видео

В примере с лошадью v3 закрепляет штрихи в локальных координатах каждой кости. В v4 добавлены постоянная длина костей, обратная кинематика и фиксация копыт при опоре. Для раскадровки и рендеринга используется одна функция расчёта поз. Бирюзовым отмечена ближняя сторона, оранжевым — дальняя, белым — позвоночник и хвост. Проверьте цикл целиком, затем привяжите текстуры, создайте пробный фрагмент и проверьте итоговый ролик.

[Скелет и локальные текстуры в v3](skills/optical-illusion-video-en/references/skeletal-animation.md) · [Раскадровка и опора копыт в v4](skills/optical-illusion-video-en/references/gallop-v4.md)

![Раскадровка и опора копыт в v4](skills/optical-illusion-video-en/examples/vanishing-gallop-v4/rig-board.png)

Потребуются Python 3.10+, NumPy, OpenCV, FFmpeg, ffprobe и libx264. Запустите команды из корня репозитория, чтобы проверить зависимости и узнать номер следующей версии без записи файлов. Без `--check-only` скрипт попробует установить недостающие компоненты.

```sh
python -B skills/optical-illusion-video-en/scripts/preflight.py --check-only
python -B skills/optical-illusion-video-en/scripts/version.py vanishing-dog
```

## Результаты и версии

Проекты хранятся в `output/{video_title}/`. Материалы, скрипты для повторного запуска, пробы и диагностика разделены по версиям, начиная с `v1`. Ниже показан пример локальной структуры. Созданные ролики и история работы не входят в репозиторий.

```text
output/vanishing-dog/
├── assets/v1/
├── source/v1/
├── analysis/v1/
└── vanishing-dog-v1.mp4
```

## Репозитории проекта

- `GitHub` [https://github.com/shines77/optical-illusion-video](https://github.com/shines77/optical-illusion-video)
- `Gitee` [https://gitee.com/shines77/optical-illusion-video](https://gitee.com/shines77/optical-illusion-video)

## Лицензия

Проект [shines77](mailto:gz_shines@msn.com) распространяется по [лицензии MIT](LICENSE).
