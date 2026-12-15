# Optical Illusion Video

[![Release](https://img.shields.io/github/v/release/shines77/optical-illusion-videos-releases?label=release&color=111111)](https://github.com/shines77/optical-illusion-videos-releases/releases/latest) [![Stars](https://img.shields.io/github/stars/shines77/optical-illusion-videos?style=flat&color=111111)](https://github.com/shines77/optical-illusion-videos/stargazers)  [![License](https://img.shields.io/badge/license-MIT-111111)](LICENSE)<br>

| [简体中文](README.md) | [繁體中文](README.zh-TW.md) | English | [Français](README.fr.md) | [Español](README.es.md) | [Deutsch](README.de.md) | [Русский](README.ru.md) | [Ελληνικά](README.el.md) | [العربية](README.ar.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Tiếng Việt](README.vi.md) |

**Watch a running dog disappear when you pause.** Optical Illusion Video is an AI agent skill for motion camouflage, apparent motion, rotation reversal, perspective, color and pattern illusions. Both language packs are at version `1.0.0`.

**[Play the original running dog clip, then pause it](examples/GPT-6.3-Astra-running-dog.mp4)**

In our reconstruction, colored strokes follow the dog's bones while the background moves left. Both layers have similar distributions of color, size and density. During playback, groups of strokes moving together reveal the dog. Pausing removes that cue.

## Quick start

[简体中文 · optical-illusion-video](skills/optical-illusion-video/SKILL.md) · [English · optical-illusion-video-en](skills/optical-illusion-video-en/SKILL.md)

Choose one language pack. Ask your agent to read its `SKILL.md` directly or copy the entire skill directory into the host's skill folder, such as `~/.codex/skills/` for Codex. Keep the scripts, references and examples together.

On first use, both skills share [one verified reference video](skills/optical-illusion-video-en/examples/running-dog.md) in your workspace’s `examples/` folder. A full checkout already includes it. For a missing file, the agent tries GitHub and Gitee, starting with Gitee for Simplified Chinese prompts. If both fail, it gives you the download links and save path.

You can also ask your agent to install the skill.

```text
Please install the skill at https://github.com/shines77/optical-illusion-video/tree/master/skills/optical-illusion-video-en in the current repository or workspace.
```

Try this request in a session that supports skills.

```text
$optical-illusion-video-en
Make a 16:9, 1080p, 60 fps, 15-second MP4 video of a galloping horse.
```

Or invoke the skill by name alone. The agent asks about **the effect and action, video settings and image tools or models**, shows the reference and available options, then confirms the title and revision. You can specify MCP, another skill or no image generation. To review the motion first, add “Show me the skeleton storyboard and wait for approval before rendering.”

## From rig to video

[Running dog v5](skills/optical-illusion-video-en/references/running-dog.md) keeps the v4 rig and adds chisel strokes. [Galloping horse v5](skills/optical-illusion-video-en/references/gallop-v5.md) applies them to 38 layers, brings the near legs in front of the torso and selects a fixed texture patch for each hoof. Both examples include scripts to rebuild and verify the video.

Videos loop seamlessly by default. When timing conflicts with the original speed, the agent offers alternative durations and rate changes for you to choose from. The [running dog v4 example](skills/optical-illusion-video-en/references/running-dog.md) keeps the v3 loop's five 180-frame strides in 15 seconds. Rebuild the full movie from the [storyboard](skills/optical-illusion-video-en/examples/vanishing-dog-v4/rig-board.png). The example anchors textures to 31 parts, smooths their boundaries and checks silhouettes, overlaps and visible seams on pause separately.

In the horse example, v3 anchors strokes in each bone's local coordinates. V4 adds fixed lengths, inverse kinematics and hoof contact constraints. The board below uses the same pose function as the renderer. Cyan and orange mark the near and far sides. White traces the spine and tail. Review the poses and the complete cycle before binding textures, testing a short clip and verifying the full render.

[V3 skeleton and local textures](skills/optical-illusion-video-en/references/skeletal-animation.md) · [V4 storyboard and hoof contact](skills/optical-illusion-video-en/references/gallop-v4.md)

![V5 storyboard and depth layers](skills/optical-illusion-video-en/examples/vanishing-gallop-v5/rig-board.png)

Production requires Python 3.10+, NumPy, OpenCV, FFmpeg, ffprobe and libx264. From the repository root, check dependencies and the next available revision without writing files. Omit `--check-only` to let preflight attempt to install missing dependencies.

```sh
python -B skills/optical-illusion-video-en/scripts/preflight.py --check-only
python -B skills/optical-illusion-video-en/scripts/version.py vanishing-dog
```

## Output and revisions

The [project index](output/README.md) lists completed revisions and storyboards awaiting review. The [galloping horse](output/vanishing-gallop/README.md) and [running dog](output/vanishing-dog/README.md) pages include a reusable skill prompt, settings and reproduction commands for each revision. Run the archived scripts to rebuild a revision. To create a variation, adapt its prompt and choose a new revision number.

Git tracks the index, project READMEs, versioned source, required small parameter files and selected storyboards. Movies, trials, caches and reproducible assets stay local. On a fresh checkout, the version tool reads `source/vN/` to find the next free number. Resume a pending storyboard under its existing number.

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

Released under the [MIT License](LICENSE) by [shines77](mailto:gz_shines@msn.com).
