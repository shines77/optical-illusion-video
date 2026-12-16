# Optical Illusion Video

[![Release](https://img.shields.io/github/v/release/shines77/optical-illusion-video?label=release&color=111111)](https://github.com/shines77/optical-illusion-video/releases/latest) [![Stars](https://img.shields.io/github/stars/shines77/optical-illusion-video?style=flat&color=111111)](https://github.com/shines77/optical-illusion-video/stargazers)  [![License](https://img.shields.io/badge/license-MIT-111111)](LICENSE)<br>

| [简体中文](README.md) | [繁體中文](README.zh-TW.md) | English | [Français](README.fr.md) | [Español](README.es.md) | [Deutsch](README.de.md) | [Русский](README.ru.md) | [Ελληνικά](README.el.md) | [العربية](README.ar.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Tiếng Việt](README.vi.md) |

**Watch a running dog disappear when you pause.** Optical Illusion Video is an AI agent skill for motion camouflage, apparent motion, rotation reversal, perspective, color and pattern illusions. Both language packs are at version `1.0.0`.

**[Play the original running dog clip, then pause it](examples/GPT-6.3-Astra-running-dog.mp4)**

In our reconstruction, colored strokes follow the dog's bones while the background moves left. Both layers have similar distributions of color, size and density. During playback, groups of strokes moving together reveal the dog. Pausing removes that cue.

## Quick start

[简体中文 · optical-illusion-video](skills/optical-illusion-video/SKILL.md) · [English · optical-illusion-video-en](skills/optical-illusion-video-en/SKILL.md)

Choose one language pack. Ask your agent to read its `SKILL.md` directly or copy the entire skill directory into the host's skill folder, such as `~/.codex/skills/` for Codex. Keep the scripts, references and examples together.

Both skills share the [original reference clip](skills/optical-illusion-video-en/examples/running-dog.md) in the workspace’s `examples/` folder. First use checks its size and SHA-256. A full checkout already includes the clip. If the clip is missing, the script tries Gitee first for Simplified Chinese prompts and GitHub first for other or unknown languages. It requests raw files anonymously and falls back to the other host. Only after three failed Python attempts does the script check for curl, install it if missing and retry both hosts in the same order. If that fails, the agent links to both repositories’ `examples/` directories and gives the destination. Open either directory and select `GPT-6.3-Astra-running-dog.mp4` to download the clip.

You can also ask your agent to install the skill.

```text
Please install the skill at https://github.com/shines77/optical-illusion-video/tree/master/skills/optical-illusion-video-en in the current repository or workspace.
```

Try this request in a session that supports skills.

```text
$optical-illusion-video-en
Make a 15-second MP4 of a galloping horse in 1:1 at 1080x1080 and 60 fps.
```

Or invoke the skill by name alone. The agent asks about **the effect and action, video settings, image tools or models, and who will handle music**, shows the reference and available options, then confirms the title and revision. You can specify MCP, another skill or no image generation. To review the motion first, add “Show me the skeleton storyboard and wait for approval before rendering.”

## Choosing a format and soundtrack

For motion illusions on mobile feeds such as X (Twitter, x.com), Douyin, TikTok and Xiaohongshu, we recommend a **1:1** square frame. Even on desktop, X limits the width of the reading column. A square frame gives the running animal more room at that width. For a primarily desktop audience, such as viewers on Bilibili (bilibili.com), we recommend **16:9** landscape.

If the agent composes the music, listen to the full standalone tracks first. The agent adds each track to its video only after you approve that take. You can also request video without audio and add your own music.

AAC · [Running dog](examples/vanishing-dog-square-v1.aac) · [Galloping horse](examples/vanishing-gallop-square-v1.aac) · [Music guide](skills/optical-illusion-video-en/references/bgm.md)

Use `--asset bgm` to prepare both AAC tracks under the [example download policy](skills/optical-illusion-video-en/examples/running-dog.md). Add `--with-audio` to preflight to check the AAC encoder for agent-produced music. Skip this step if you handle music yourself. Reference IDs are independent of movie revisions.

Choose upbeat background music (BGM) with a clear beat. Guitar syncopation, a springy bass line or a change in drum intensity can all create a groove. Compare the [listening notes](skills/optical-illusion-video-en/references/bgm.md), match accents to footfalls and keep the rhythm steady across the loop.

## From rig to video

[Running dog v5](skills/optical-illusion-video-en/references/running-dog.md) uses the v4 rig with chisel strokes. [Galloping horse v5](skills/optical-illusion-video-en/references/gallop-v5.md) binds textures to 38 parts, places near limbs over the shoulders and hips, and selects a fixed patch for each hoof based on its motion relative to the background during contact. Both examples can be rebuilt and verified independently.

Videos loop seamlessly by default. If speed and duration conflict, the agent offers alternative durations and rate changes for you to choose from. The [v4 dog storyboard](skills/optical-illusion-video-en/examples/vanishing-dog-v4/rig-board.png) also drives v5. Five 180-frame strides fill 15 seconds. Each of the 31 parts has a separate texture. Smoothing applies only to their boundaries. Check silhouettes, internal overlaps, seams on pause and the decoded loop transition separately.

In the horse example, v3 anchors strokes in each bone's local coordinates. V4 adds fixed lengths, inverse kinematics and hoof contact constraints. The board below uses the same pose function as the renderer. Cyan and orange mark the near and far sides. White traces the spine and tail. Review the poses and the complete cycle before binding textures, testing a short clip and verifying the full render.

[V3 skeleton and local textures](skills/optical-illusion-video-en/references/skeletal-animation.md) · [V4 storyboard and hoof contact](skills/optical-illusion-video-en/references/gallop-v4.md)

![Galloping horse v5 storyboard and depth layers](skills/optical-illusion-video-en/examples/vanishing-gallop-v5/rig-board.png)

Production requires Python 3.10+, NumPy, OpenCV, FFmpeg, ffprobe and libx264. From the repository root, check dependencies and the next available revision without writing files. Omit `--check-only` to let preflight attempt to install missing dependencies.

```sh
python -B skills/optical-illusion-video-en/scripts/preflight.py --check-only
python -B skills/optical-illusion-video-en/scripts/version.py vanishing-dog
```

## Output and revisions

Open the [project index](output/README.md) for [galloping horse](output/vanishing-gallop/README.md) and [running dog](output/vanishing-dog/README.md) prompts, parameters and commands by revision. Run archived scripts to rebuild a revision or adapt a prompt under a new number. The [second project prompt](docs/reverse-prompt.md#v2) covers the entire workflow from storyboard to bilingual skills in Chinese and English. The original prompt is preserved.

Git tracks the index, project READMEs, versioned source, required parameters and selected storyboards. Movies, trials, caches and reproducible assets stay local. A fresh checkout reads `source/vN/` to determine the next free number. Resume an approved storyboard under its existing number.

```text
output/
├── README.md
└── vanishing-dog/
    ├── README.md
    ├── source/v1/
    ├── analysis/v1/rig-board.png
    ├── assets/v1/                 (as needed)
    └── vanishing-dog-v1.mp4       (local render)
```

## Project repositories

- `GitHub` [https://github.com/shines77/optical-illusion-video](https://github.com/shines77/optical-illusion-video)
- `Gitee` [https://gitee.com/shines77/optical-illusion-video](https://gitee.com/shines77/optical-illusion-video)

## License

Code and documentation by [shines77](mailto:gz_shines@msn.com) are available under the [MIT License](LICENSE). The two AAC files use [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The original rights holder reserves all rights to the reference MP4. This project grants no additional license for it.

[Media terms](examples/README.md) · [Changelog](CHANGELOG.md)
