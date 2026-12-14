# Optical Illusion Video

[![Release](https://img.shields.io/github/v/release/shines77/optical-illusion-videos-releases?label=release&color=111111)](https://github.com/shines77/optical-illusion-videos-releases/releases/latest) [![Stars](https://img.shields.io/github/stars/shines77/optical-illusion-videos?style=flat&color=111111)](https://github.com/shines77/optical-illusion-videos/stargazers)  [![License](https://img.shields.io/badge/license-MIT-111111)](LICENSE)<br>

| [简体中文](README.md) | [繁體中文](README.zh-TW.md) | [English](README.en.md) | [Français](README.fr.md) | Español | [Deutsch](README.de.md) | [Русский](README.ru.md) | [Ελληνικά](README.el.md) | [العربية](README.ar.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Tiếng Việt](README.vi.md) |

**El perro corre y desaparece al pausar el vídeo.** Optical Illusion Video es una habilidad para agentes de IA que permite crear camuflaje por movimiento, movimiento aparente, inversión del giro e ilusiones de perspectiva, color y patrones. Ambas ediciones están en la versión `1.0.0`.

**[Reproduce el vídeo original del perro y ponlo en pausa](skills/optical-illusion-video-en/examples/running-dog.mp4)**

En nuestra recreación, los trazos de colores siguen los huesos del perro mientras el fondo se desplaza hacia la izquierda. Las dos capas tienen colores, tamaños y densidades similares. El movimiento conjunto revela la silueta. Al pausar, esa pista desaparece.

## Primeros pasos

[简体中文 · optical-illusion-video](skills/optical-illusion-video/SKILL.md) · [English · optical-illusion-video-en](skills/optical-illusion-video-en/SKILL.md)

Elige una edición. Pide al agente que lea su `SKILL.md` o copia la carpeta completa en el directorio de habilidades de la aplicación, por ejemplo `~/.codex/skills/` en Codex. Conserva los scripts, las referencias y los ejemplos.

También puedes pedir al agente que instale la habilidad.

```text
Instala la habilidad de https://github.com/shines77/optical-illusion-video/tree/master/skills/optical-illusion-video-en en el repositorio o espacio de trabajo actual.
```

Prueba esta petición en una sesión compatible.

```text
$optical-illusion-video-en
Crea un vídeo MP4 de 15 segundos en 16:9, 1080p y 60 fotogramas por segundo con un caballo al galope.
```

También puedes indicar solo el nombre de la habilidad. El agente pregunta por **el efecto y la acción, los ajustes del vídeo y las herramientas de generación de imágenes**, muestra la referencia y las opciones y confirma el título y la versión. Puedes usar MCP, otra habilidad o prescindir de imágenes generadas. Para revisar el movimiento, añade «Muéstrame el guion gráfico del esqueleto y espera mi aprobación antes de renderizar».

## Del esqueleto al vídeo

En el ejemplo del caballo, la v3 fija los trazos en las coordenadas locales de cada hueso. La v4 añade longitudes fijas, cinemática inversa y restricciones de apoyo de los cascos. El guion gráfico y el renderizado usan la misma función de pose. El turquesa indica el lado cercano, el naranja el lejano y el blanco la columna y la cola. Revisa el ciclo completo antes de vincular las texturas, probar un fragmento y verificar el resultado final.

[Esqueleto y texturas locales de la v3](skills/optical-illusion-video-en/references/skeletal-animation.md) · [Guion gráfico y apoyo de los cascos en la v4](skills/optical-illusion-video-en/references/gallop-v4.md)

![Guion gráfico y apoyo de los cascos en la v4](skills/optical-illusion-video-en/examples/vanishing-gallop-v4/rig-board.png)

Se necesitan Python 3.10+, NumPy, OpenCV, FFmpeg, ffprobe y libx264. Desde la raíz del repositorio, estos comandos comprueban las dependencias y la siguiente versión sin escribir archivos. Quita `--check-only` para intentar instalar lo que falte.

```sh
python -B skills/optical-illusion-video-en/scripts/preflight.py --check-only
python -B skills/optical-illusion-video-en/scripts/version.py vanishing-dog
```

## Archivos y versiones

Cada proyecto se guarda en `output/{video_title}/`. Los recursos, scripts reproducibles, pruebas y diagnósticos se organizan por versión a partir de `v1`. El ejemplo muestra la salida local. Los vídeos generados y su historial quedan fuera del repositorio.

```text
output/vanishing-dog/
├── assets/v1/
├── source/v1/
├── analysis/v1/
└── vanishing-dog-v1.mp4
```

## Repositorios del proyecto

- `GitHub` [https://github.com/shines77/optical-illusion-video](https://github.com/shines77/optical-illusion-video)
- `Gitee` [https://gitee.com/shines77/optical-illusion-video](https://gitee.com/shines77/optical-illusion-video)

## Licencia

Proyecto de [shines77](mailto:gz_shines@msn.com) con [licencia MIT](LICENSE).
