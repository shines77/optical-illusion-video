# Optical Illusion Video

[![Release](https://img.shields.io/github/v/release/shines77/optical-illusion-video?label=release&color=111111)](https://github.com/shines77/optical-illusion-video/releases/latest) [![Stars](https://img.shields.io/github/stars/shines77/optical-illusion-video?style=flat&color=111111)](https://github.com/shines77/optical-illusion-video/stargazers)  [![License](https://img.shields.io/badge/license-MIT-111111)](LICENSE)<br>

| [简体中文](README.md) | [繁體中文](README.zh-TW.md) | [English](README.en.md) | [Français](README.fr.md) | Español | [Deutsch](README.de.md) | [Русский](README.ru.md) | [Ελληνικά](README.el.md) | [العربية](README.ar.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Tiếng Việt](README.vi.md) |

**El perro corre y desaparece al pausar el vídeo.** Optical Illusion Video es una habilidad para agentes de IA que permite crear camuflaje por movimiento, movimiento aparente, inversión del giro e ilusiones de perspectiva, color y patrones. Ambas ediciones están en la versión `1.0.0`.

**[Reproduce el vídeo original del perro y ponlo en pausa](examples/GPT-6.3-Astra-running-dog.mp4)**

En nuestra recreación, los trazos de colores siguen los huesos del perro mientras el fondo se desplaza hacia la izquierda. Las dos capas tienen colores, tamaños y densidades similares. El movimiento conjunto revela la silueta. Al pausar, esa pista desaparece.

## Primeros pasos

[简体中文 · optical-illusion-video](skills/optical-illusion-video/SKILL.md) · [English · optical-illusion-video-en](skills/optical-illusion-video-en/SKILL.md)

Elige una edición. Pide al agente que lea su `SKILL.md` o copia la carpeta completa en el directorio de habilidades de la aplicación, por ejemplo `~/.codex/skills/` en Codex. Conserva los scripts, las referencias y los ejemplos.

Ambas ediciones comparten el [vídeo de referencia](skills/optical-illusion-video-en/examples/running-dog.md) en `examples/` del espacio de trabajo. Al primer uso se comprueban el tamaño y el SHA-256. Una copia completa funciona sin conexión. Si falta el archivo, el script solicita el original sin autenticarse. Para las solicitudes en chino simplificado, prueba primero Gitee. En los demás casos, empieza por GitHub. Si falla un sitio, prueba el otro. Solo después de tres intentos fallidos con Python, el script comprueba si curl está disponible. Si falta, intenta instalarlo y luego vuelve a probar ambos sitios con curl en el mismo orden. Si la descarga sigue fallando, el agente facilita los enlaces a las carpetas `examples/` de ambos repositorios e indica dónde guardar el archivo. Abre cualquiera de las dos carpetas y selecciona `GPT-6.3-Astra-running-dog.mp4` para descargar el vídeo.

También puedes pedir al agente que instale la habilidad.

```text
Instala la habilidad de https://github.com/shines77/optical-illusion-video/tree/master/skills/optical-illusion-video-en en el repositorio o espacio de trabajo actual.
```

Prueba esta petición en una sesión compatible.

```text
$optical-illusion-video-en
Crea un vídeo MP4 de 15 segundos de un caballo al galope en formato 1:1 (1080x1080) a 60 fotogramas por segundo.
```

También puedes indicar solo el nombre de la habilidad. El agente pregunta por **el efecto y la acción, los ajustes del vídeo, las herramientas de generación de imágenes y quién se encargará de la música**, muestra la referencia y las opciones y confirma el título y la versión. Puedes usar MCP, otra habilidad o prescindir de imágenes generadas. Para revisar el movimiento, añade «Muéstrame el guion gráfico del esqueleto y espera mi aprobación antes de renderizar».

## Formato y música para la publicación

Para publicar estas ilusiones en plataformas que se consultan sobre todo desde el móvil, como X (Twitter, x.com), Douyin, TikTok y Xiaohongshu, recomendamos el formato cuadrado **1:1**. Incluso en el ordenador, X limita el ancho de la columna de lectura. Con el formato cuadrado, el animal se ve más grande. Si el público suele ver los vídeos en el ordenador, por ejemplo en Bilibili (bilibili.com), recomendamos el formato horizontal **16:9**.

Si el agente compone la música, primero podrás escuchar las pistas completas. El agente solo incorporará cada pista cuando la apruebes. También puedes pedir un vídeo sin audio y añadir tu propia música.

AAC · [Perro corriendo](examples/vanishing-dog-square-v1.aac) · [Caballo al galope](examples/vanishing-gallop-square-v1.aac) · [Guía musical](skills/optical-illusion-video-en/references/bgm.md)

Usa `--asset bgm` para obtener ambas pistas AAC según la [guía de descarga](skills/optical-illusion-video-en/examples/running-dog.md). Si el agente prepara la música, añade `--with-audio` a la comprobación previa para verificar el codificador AAC. El identificador v1 de los ejemplos es independiente de las versiones del vídeo.

Elige música de fondo (BGM) alegre y con un ritmo marcado. Haz coincidir los tiempos fuertes con el contacto de las patas o los cascos con el suelo y mantén el ritmo al reiniciarse el bucle.

## Del esqueleto al vídeo

[El perro v5](skills/optical-illusion-video-en/references/running-dog.md) conserva el esqueleto de la v4 y usa trazos biselados. [El caballo v5](skills/optical-illusion-video-en/references/gallop-v5.md) tiene 38 texturas independientes. Las patas cercanas pasan por delante del hombro y la cadera. El movimiento de cada casco respecto al fondo durante el apoyo determina qué zona de textura se mantiene fija. Ambos ejemplos se pueden reconstruir y verificar por separado.

Los vídeos se repiten sin saltos por defecto. Si la velocidad y la duración son incompatibles, el agente propone duraciones y cambios de velocidad para que elijas. El [guion gráfico del perro v4](skills/optical-illusion-video-en/examples/vanishing-dog-v4/rig-board.png) también sirve para la v5. Cinco zancadas de 180 fotogramas ocupan 15 segundos. Cada una de las 31 partes tiene su propia textura. Solo se suavizan los bordes. Comprueba por separado el contorno, las superposiciones, las uniones en pausa y la transición del bucle tras la decodificación.

En el ejemplo del caballo, la v3 fija los trazos en las coordenadas locales de cada hueso. La v4 añade longitudes fijas, cinemática inversa y restricciones de apoyo de los cascos. El guion gráfico y el renderizado usan la misma función de pose. El turquesa indica el lado cercano, el naranja el lejano y el blanco la columna y la cola. Revisa el ciclo completo antes de vincular las texturas, probar un fragmento y verificar el resultado final.

[Esqueleto y texturas locales de la v3](skills/optical-illusion-video-en/references/skeletal-animation.md) · [Guion gráfico y apoyo de los cascos en la v4](skills/optical-illusion-video-en/references/gallop-v4.md)

![Caballo v5, guion gráfico y orden de las capas](skills/optical-illusion-video-en/examples/vanishing-gallop-v5/rig-board.png)

Se necesitan Python 3.10+, NumPy, OpenCV, FFmpeg, ffprobe y libx264. Desde la raíz del repositorio, estos comandos comprueban las dependencias y la siguiente versión sin escribir archivos. Quita `--check-only` para intentar instalar lo que falte.

```sh
python -B skills/optical-illusion-video-en/scripts/preflight.py --check-only
python -B skills/optical-illusion-video-en/scripts/version.py vanishing-dog
```

## Archivos y versiones

El [índice de proyectos](output/README.md) enlaza las instrucciones, parámetros y comandos de cada versión del [caballo](output/vanishing-gallop/README.md) y del [perro](output/vanishing-dog/README.md). Ejecuta los scripts archivados para reproducir una versión o adapta las instrucciones con un número nuevo. La [segunda versión de las instrucciones](docs/reverse-prompt.md#v2) cubre en chino e inglés el proceso desde el guion gráfico hasta las dos habilidades. Se conserva la primera versión.

Git guarda el índice, los README, el código de cada versión, los parámetros necesarios y una selección de guiones gráficos. Los vídeos, pruebas, cachés y recursos reproducibles se quedan en local. Tras clonar el repositorio, `source/vN/` permite calcular el siguiente número. Conserva el número del guion aprobado al reanudarlo.

```text
output/
├── README.md
└── vanishing-dog/
    ├── README.md
    ├── source/v1/
    ├── analysis/v1/rig-board.png
    ├── assets/v1/                 (según se necesite)
    └── vanishing-dog-v1.mp4       (vídeo local)
```

## Repositorios del proyecto

- `GitHub` [https://github.com/shines77/optical-illusion-video](https://github.com/shines77/optical-illusion-video)
- `Gitee` [https://gitee.com/shines77/optical-illusion-video](https://gitee.com/shines77/optical-illusion-video)

## Licencia

El código y la documentación de [shines77](mailto:gz_shines@msn.com) se distribuyen bajo la [licencia MIT](LICENSE). Los dos archivos AAC usan [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). El titular original se reserva todos los derechos sobre el MP4 de referencia. El proyecto no concede ninguna licencia adicional sobre el vídeo.

[Licencias de los medios](examples/README.md) · [Historial de cambios](CHANGELOG.md)
