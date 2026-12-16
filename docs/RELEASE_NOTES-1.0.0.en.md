# Optical Illusion Video 1.0.0

Make a running animal appear in motion and disappear into texture when playback stops. Two standalone skills cover the process from skeletal storyboards to looping videos and support other visual illusions.

## Get started

Choose the [English skill](https://github.com/shines77/optical-illusion-video/tree/master/skills/optical-illusion-video-en) or the [Chinese skill](https://github.com/shines77/optical-illusion-video/tree/master/skills/optical-illusion-video). Keep the entire folder together. Ask your agent to read its `SKILL.md` or install it in your host's skills directory. Invoking the skill by name prompts for the desired effect, video settings, image tools and music preferences.

```text
$optical-illusion-video-en
Make a 15-second MP4 of a galloping horse in 1:1 at 1080x1080 and 60 fps.
```

## Highlights

- Fixed-length bones, joint constraints and layered textures support checks for occlusion, foot contact and visible edges on pause. Loops are seamless by default. Choose a trade-off if speed and duration conflict.
- Review a storyboard on request. Listen to and approve each standalone track before the agent adds it to the video, or request silent output.
- The [project index](https://github.com/shines77/optical-illusion-video/tree/master/output) covers square, landscape and portrait examples. The square dog and horse v5 videos run for 15 seconds at 1080×1080 and 60 fps. Git stores source, prompts and selected storyboards. Renders and preview tracks remain local.

## Requirements and licensing

Use Python 3.10+, NumPy, OpenCV, FFmpeg, ffprobe and libx264. Add `--with-audio` to preflight for soundtracks. Full checkouts can reuse the examples offline. Standalone skills fetch them from GitHub or Gitee as needed.

Code and documentation use [MIT](https://github.com/shines77/optical-illusion-video/blob/master/LICENSE). The two reference AAC files use CC BY-SA 4.0. The original rights holder reserves all rights to the MP4 and this project grants no additional license for it. See [media terms](https://github.com/shines77/optical-illusion-video/tree/master/examples).
