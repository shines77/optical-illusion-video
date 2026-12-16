# Optical Illusion Video

[![Release](https://img.shields.io/github/v/release/shines77/optical-illusion-video?label=release&color=111111)](https://github.com/shines77/optical-illusion-video/releases/latest) [![Stars](https://img.shields.io/github/stars/shines77/optical-illusion-video?style=flat&color=111111)](https://github.com/shines77/optical-illusion-video/stargazers)  [![License](https://img.shields.io/badge/license-MIT-111111)](LICENSE)<br>

| [简体中文](README.md) | [繁體中文](README.zh-TW.md) | [English](README.en.md) | [Français](README.fr.md) | [Español](README.es.md) | Deutsch | [Русский](README.ru.md) | [Ελληνικά](README.el.md) | [العربية](README.ar.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Tiếng Việt](README.vi.md) |

**Der Hund läuft und verschwindet, sobald das Video pausiert.** Optical Illusion Video ist ein Skill für KI-Agenten. Er erzeugt Bewegungstarnung, Scheinbewegungen, Drehrichtungsumkehr sowie Perspektiv-, Farb- und Mustertäuschungen. Beide Sprachpakete haben die Version `1.0.0`.

**[Das Originalvideo des laufenden Hundes abspielen und anhalten](examples/GPT-6.3-Astra-running-dog.mp4)**

In unserer Umsetzung folgen farbige Striche den Knochen des Hundes, während sich der Hintergrund nach links bewegt. Farben, Größen und Dichte der Striche sind ähnlich verteilt. Die gemeinsame Bewegung lässt den Umriss erkennen. Im Standbild fehlt dieser Hinweis.

## Erste Schritte

[简体中文 · optical-illusion-video](skills/optical-illusion-video/SKILL.md) · [English · optical-illusion-video-en](skills/optical-illusion-video-en/SKILL.md)

Wähle ein Sprachpaket. Lass den Agenten die zugehörige `SKILL.md` lesen oder kopiere den gesamten Skill-Ordner in das Skill-Verzeichnis der Anwendung, bei Codex etwa nach `~/.codex/skills/`. Behalte Skripte, Referenzen und Beispiele zusammen.

Beide Ausgaben verwenden den [Referenzfilm](skills/optical-illusion-video-en/examples/running-dog.md) im Ordner `examples/` des Arbeitsbereichs. Beim ersten Start werden Größe und SHA-256 geprüft. Ein vollständiger Klon funktioniert offline. Fehlt die Datei, lädt das Skript die Rohdaten ohne Anmeldung. Bei Anfragen auf vereinfachtem Chinesisch hat Gitee Vorrang, sonst GitHub. Bei Fehlern wechselt es zum anderen Anbieter. Erst nach drei fehlgeschlagenen Downloadversuchen mit Python prüft das Skript, ob curl verfügbar ist. Falls curl fehlt, versucht das Skript, es zu installieren. Anschließend versucht es den Download mit curl bei beiden Anbietern in derselben Reihenfolge. Schlägt auch das fehl, nennt der Agent den Zielpfad und verlinkt die Ordner `examples/` beider Repositorys. Öffne einen der Ordner und wähle `GPT-6.3-Astra-running-dog.mp4` aus, um das Video herunterzuladen.

Du kannst auch den Agenten mit der Installation beauftragen.

```text
Bitte installiere den Skill von https://github.com/shines77/optical-illusion-video/tree/master/skills/optical-illusion-video-en im aktuellen Repository oder Arbeitsbereich.
```

Probiere in einer Sitzung mit Skill-Unterstützung diese Anfrage aus.

```text
$optical-illusion-video-en
Erstelle ein 15 Sekunden langes MP4-Video eines galoppierenden Pferdes im Format 1:1 (1080x1080) mit 60 Bildern pro Sekunde.
```

Du kannst auch nur den Skill-Namen eingeben. Der Agent fragt nach **Effekt und Bewegung, Videoeinstellungen, Werkzeugen zur Bilderzeugung und der gewünschten Musikproduktion**, zeigt Referenz und Optionen und bestätigt Titel und Version. Du kannst MCP, einen anderen Skill oder keine Bilderzeugung wählen. Zur Freigabe der Bewegung ergänze „Zeige mir zuerst das Skelett-Storyboard und warte vor dem Rendern auf meine Zustimmung.“

## Bildformat und Musik für die Veröffentlichung

Für solche Illusionen im mobilen Feed von X (Twitter, x.com), Douyin, TikTok und Xiaohongshu empfehlen wir das quadratische Format **1:1**. Auch am PC ist die Lesespalte bei X schmal. Im Quadrat erscheint das laufende Tier bei gleicher Spaltenbreite größer. Sieht dein Publikum die Videos vor allem am PC, etwa auf Bilibili (bilibili.com), empfehlen wir das Querformat **16:9**.

Wenn der Agent die Musik komponiert, bekommst du zuerst die vollständigen Audiodateien zum Anhören. Erst nach deiner Freigabe fügt er den jeweiligen Titel ins Video ein. Du kannst auch ein Video ohne Tonspur anfordern und es selbst vertonen.

AAC · [Laufender Hund](examples/vanishing-dog-square-v1.aac) · [Galoppierendes Pferd](examples/vanishing-gallop-square-v1.aac) · [Musikanleitung](skills/optical-illusion-video-en/references/bgm.md)

Mit `--asset bgm` erhältst du beide AAC-Dateien gemäß der [Downloadanleitung](skills/optical-illusion-video-en/examples/running-dog.md). Wenn der Agent die Musik erstellt, prüfe mit `--with-audio` beim Vorabtest auch den AAC-Encoder. Die Kennung v1 der Hörbeispiele ist unabhängig von der Videoversion.

Wähle fröhliche Hintergrundmusik (BGM) mit einem klaren Rhythmus. Stimme die betonten Schläge auf das Aufsetzen der Pfoten oder Hufe ab und achte darauf, dass der Takt beim Übergang zur nächsten Schleife erhalten bleibt.

## Vom Skelett zum Video

[Hund v5](skills/optical-illusion-video-en/references/running-dog.md) verwendet das Skelett aus v4 mit abgeschrägten Pinselstrichen. [Pferd v5](skills/optical-illusion-video-en/references/gallop-v5.md) hat 38 getrennte Texturen. Die kameranahen Beine überdecken Schulter und Hüfte. Für jeden Huf wird anhand der Bewegung relativ zum Hintergrund in der Stützphase ein fester Texturausschnitt gewählt. Beide Beispiele lassen sich unabhängig erstellen und prüfen.

Videos laufen standardmäßig in einer nahtlosen Schleife. Passen Tempo und Dauer nicht zusammen, bietet der Agent alternative Laufzeiten und Tempoänderungen zur Auswahl an. Das [Storyboard von Hund v4](skills/optical-illusion-video-en/examples/vanishing-dog-v4/rig-board.png) gilt auch für v5. Fünf Zyklen mit je 180 Bildern dauern 15 Sekunden. Alle 31 Teile haben eigene Texturen. Nur die Übergänge werden geglättet. Prüfe Außenkontur, Überdeckungen, sichtbare Nähte im Standbild und den Schleifenübergang nach der Dekodierung getrennt.

Beim Pferd verankert v3 die Striche im lokalen Koordinatensystem jedes Knochens. V4 ergänzt feste Knochenlängen, inverse Kinematik und Bodenkontakt der Hufe. Storyboard und Renderer verwenden dieselbe Posenfunktion. Türkis und Orange markieren die nahe und die ferne Seite, Weiß die Wirbelsäule und den Schweif. Prüfe den ganzen Zyklus, bevor du die Texturen bindest, einen Ausschnitt testest und das Ergebnis kontrollierst.

[Skelett und lokale Texturen in v3](skills/optical-illusion-video-en/references/skeletal-animation.md) · [Storyboard und Hufkontakt in v4](skills/optical-illusion-video-en/references/gallop-v4.md)

![Pferd v5 mit Storyboard und Ebenenfolge](skills/optical-illusion-video-en/examples/vanishing-gallop-v5/rig-board.png)

Benötigt werden Python 3.10+, NumPy, OpenCV, FFmpeg, ffprobe und libx264. Im Stammverzeichnis prüfen diese Befehle die Abhängigkeiten und die nächste Versionsnummer, ohne Dateien zu schreiben. Ohne `--check-only` versucht das Skript, fehlende Komponenten zu installieren.

```sh
python -B skills/optical-illusion-video-en/scripts/preflight.py --check-only
python -B skills/optical-illusion-video-en/scripts/version.py vanishing-dog
```

## Ausgabe und Versionen

Der [Projektindex](output/README.md) führt zu den Prompts, Parametern und Befehlen jeder Fassung von [Pferd](output/vanishing-gallop/README.md) und [Hund](output/vanishing-dog/README.md). Die archivierten Skripte erzeugen die jeweilige Fassung erneut. Für eine Variante passe den Prompt an und wähle eine neue Nummer. Der [zweite Projektprompt](docs/reverse-prompt.md#v2) beschreibt auf Chinesisch und Englisch den Weg vom Storyboard zu beiden Skills. Die erste Fassung bleibt erhalten.

Git speichert den Index, die README-Dateien, den Quellcode jeder Fassung, erforderliche Parameter und ausgewählte Storyboards. Videos, Tests, Caches und neu erzeugbare Dateien bleiben lokal. Nach dem Klonen ergibt sich die nächste Nummer aus `source/vN/`. Ein freigegebenes Storyboard behält seine Nummer.

```text
output/
├── README.md
└── vanishing-dog/
    ├── README.md
    ├── source/v1/
    ├── analysis/v1/rig-board.png
    ├── assets/v1/                 (bei Bedarf)
    └── vanishing-dog-v1.mp4       (lokales Video)
```

## Projekt-Repositories

- `GitHub` [https://github.com/shines77/optical-illusion-video](https://github.com/shines77/optical-illusion-video)
- `Gitee` [https://gitee.com/shines77/optical-illusion-video](https://gitee.com/shines77/optical-illusion-video)

## Lizenz

Code und Dokumentation von [shines77](mailto:gz_shines@msn.com) stehen unter der [MIT-Lizenz](LICENSE). Für die beiden AAC-Dateien gilt [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Alle Rechte am MP4-Referenzvideo verbleiben beim ursprünglichen Rechteinhaber. Das Projekt erteilt dafür keine weitere Lizenz.

[Medienrechte](examples/README.md) · [Änderungen](CHANGELOG.md)
