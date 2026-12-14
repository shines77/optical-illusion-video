# Optical Illusion Video

[![Release](https://img.shields.io/github/v/release/shines77/optical-illusion-videos-releases?label=release&color=111111)](https://github.com/shines77/optical-illusion-videos-releases/releases/latest) [![Stars](https://img.shields.io/github/stars/shines77/optical-illusion-videos?style=flat&color=111111)](https://github.com/shines77/optical-illusion-videos/stargazers)  [![License](https://img.shields.io/badge/license-MIT-111111)](LICENSE)<br>

| [简体中文](README.md) | [繁體中文](README.zh-TW.md) | [English](README.en.md) | [Français](README.fr.md) | [Español](README.es.md) | Deutsch | [Русский](README.ru.md) | [Ελληνικά](README.el.md) | [العربية](README.ar.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Tiếng Việt](README.vi.md) |

**Der Hund läuft und verschwindet, sobald das Video pausiert.** Optical Illusion Video ist ein Skill für KI-Agenten. Er erzeugt Bewegungstarnung, Scheinbewegungen, Drehrichtungsumkehr sowie Perspektiv-, Farb- und Mustertäuschungen. Beide Sprachpakete haben die Version `1.0.0`.

**[Das Originalvideo des laufenden Hundes abspielen und anhalten](skills/optical-illusion-video-en/examples/running-dog.mp4)**

In unserer Umsetzung folgen farbige Striche den Knochen des Hundes, während sich der Hintergrund nach links bewegt. Farben, Größen und Dichte der Striche sind ähnlich verteilt. Die gemeinsame Bewegung lässt den Umriss erkennen. Im Standbild fehlt dieser Hinweis.

## Erste Schritte

[简体中文 · optical-illusion-video](skills/optical-illusion-video/SKILL.md) · [English · optical-illusion-video-en](skills/optical-illusion-video-en/SKILL.md)

Wähle ein Sprachpaket. Lass den Agenten die zugehörige `SKILL.md` lesen oder kopiere den gesamten Skill-Ordner in das Skill-Verzeichnis der Anwendung, bei Codex etwa nach `~/.codex/skills/`. Behalte Skripte, Referenzen und Beispiele zusammen.

Du kannst auch den Agenten mit der Installation beauftragen.

```text
Bitte installiere den Skill von https://github.com/shines77/optical-illusion-video/tree/master/skills/optical-illusion-video-en im aktuellen Repository oder Arbeitsbereich.
```

Probiere in einer Sitzung mit Skill-Unterstützung diese Anfrage aus.

```text
$optical-illusion-video-en
Erstelle ein 15 Sekunden langes MP4-Video im Format 16:9 mit 1080p und 60 Bildern pro Sekunde, das ein galoppierendes Pferd zeigt.
```

Du kannst auch nur den Skill-Namen eingeben. Der Agent fragt nach **Effekt und Bewegung, Videoeinstellungen und Werkzeugen zur Bilderzeugung**, zeigt Referenz und Optionen und bestätigt Titel und Version. Du kannst MCP, einen anderen Skill oder keine Bilderzeugung wählen. Zur Freigabe der Bewegung ergänze „Zeige mir zuerst das Skelett-Storyboard und warte vor dem Rendern auf meine Zustimmung.“

## Vom Skelett zum Video

Beim Pferd verankert v3 die Striche im lokalen Koordinatensystem jedes Knochens. V4 ergänzt feste Knochenlängen, inverse Kinematik und Bodenkontakt der Hufe. Storyboard und Renderer verwenden dieselbe Posenfunktion. Türkis und Orange markieren die nahe und die ferne Seite, Weiß die Wirbelsäule und den Schweif. Prüfe den ganzen Zyklus, bevor du die Texturen bindest, einen Ausschnitt testest und das Ergebnis kontrollierst.

[Skelett und lokale Texturen in v3](skills/optical-illusion-video-en/references/skeletal-animation.md) · [Storyboard und Hufkontakt in v4](skills/optical-illusion-video-en/references/gallop-v4.md)

![Storyboard und Hufkontakt in v4](skills/optical-illusion-video-en/examples/vanishing-gallop-v4/rig-board.png)

Benötigt werden Python 3.10+, NumPy, OpenCV, FFmpeg, ffprobe und libx264. Im Stammverzeichnis prüfen diese Befehle die Abhängigkeiten und die nächste Versionsnummer, ohne Dateien zu schreiben. Ohne `--check-only` versucht das Skript, fehlende Komponenten zu installieren.

```sh
python -B skills/optical-illusion-video-en/scripts/preflight.py --check-only
python -B skills/optical-illusion-video-en/scripts/version.py vanishing-dog
```

## Ausgabe und Versionen

Jedes Projekt liegt in `output/{video_title}/`. Materialien, ausführbare Skripte, Tests und Diagnosen sind ab `v1` nach Version geordnet. Das Beispiel zeigt die lokale Ausgabe. Erstellte Videos und frühere Fassungen verbleiben außerhalb des Repositorys.

```text
output/vanishing-dog/
├── assets/v1/
├── source/v1/
├── analysis/v1/
└── vanishing-dog-v1.mp4
```

## Projekt-Repositories

- `GitHub` [https://github.com/shines77/optical-illusion-video](https://github.com/shines77/optical-illusion-video)
- `Gitee` [https://gitee.com/shines77/optical-illusion-video](https://gitee.com/shines77/optical-illusion-video)

## Lizenz

Ein Projekt von [shines77](mailto:gz_shines@msn.com) unter der [MIT-Lizenz](LICENSE).
