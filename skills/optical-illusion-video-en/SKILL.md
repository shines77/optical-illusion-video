---
name: optical-illusion-video-en
description: >-
  Design, render, verify and revise optical illusion videos from an animation brief, video specifications and image generation preferences. Use for English-language workflows involving motion camouflage, articulated animation with bone-bound textures, apparent motion, perspective, color or pattern illusions.
metadata:
  version: "1.0.0"
  author: "shines77(gz_shines@msn.com)"
  github: "https://github.com/shines77/optical-illusion-video"
---

# Optical illusion video

Start with what viewers should perceive. Choose a technique, subject, visual style and delivery format that fit this request. Deliver a playable video when production is authorized.

## Check and install dependencies first

For analysis or production, locate Python 3.10 or later. If needed, use an available uv installation to run `uv python install 3.12` and `uv python find 3.12`. Otherwise use the system package manager to install a supported Python with venv. Planning discussions need no installations.

Run [preflight.py](scripts/preflight.py) from the workspace root. Set `$skill` to the installed skill directory and `$python` to the interpreter you located. The commands use PowerShell. Use equivalent commands on other shells.

```powershell
$s = Join-Path $skill 'scripts'
$envInfo = & $python -B "$s/preflight.py" | ConvertFrom-Json
if ($LASTEXITCODE -ne 0 -or !$envInfo.python -or $envInfo.missing) { throw "Check preflight results" }
$py = $envInfo.python
```

The default check attempts to supply missing NumPy, OpenCV, FFmpeg, ffprobe and H.264 encoding support. It reuses a working environment or creates a virtual environment in the user cache for Python packages. Use the returned `$py` throughout. Refresh PATH and check again if needed. Install any additional dependencies for the selected technique. If permissions, connectivity or authorization prevent installation, explain what is missing and complete independent work. Use `--check-only` for a read-only check. Environment setup does not confirm a revision.

On first use in each workspace, follow the [MP4 and AAC example policy](examples/running-dog.md) before showing the brief. Set `$language` from the user's prompt to `zh-Hans` for Simplified Chinese, otherwise `en` (also when uncertain). Run `& $py -B "$s/ensure_reference.py" --language $language` at the workspace root. Reuse the verified local file. Only check for curl after three failed Python attempts, installing it if missing. For `manual`, show both `examples/` directory links, the filename and the absolute destination. This setup does not start production.

For agent-produced music or a request to preview demos, run `& $py -B "$s/ensure_reference.py" --language $language --asset bgm` in the same workspace to verify or fetch both AAC tracks. Select `dog-bgm` or `gallop-bgm` for one track. Inspect each group result and link the available local files. Skip audio setup for user-managed music or a silent video.

When the agent will add music, run `& $py -B "$s/preflight.py" --with-audio` to check the AAC encoder and supply missing dependencies. Use the returned interpreter. If the check fails, report the missing encoder and continue with independent WAV previews. Skip the encoder requirement for silent videos and listening to demos.

## Collect the brief and confirm the revision

Read the request and conversation first. Discover image tools as described below. If the user invokes the skill without requirements, present these four items, include a clickable link to the original reference or its download pages and wait for a reply. Before confirmation, do not create a project folder, images, scripts or renders.

1. **Effect and animation.** What should viewers see? Ask about subject, action, illusion, visual style and pace. Invite reference images or videos and ask what to retain or improve.
2. **Video settings.** Ask where the video will be posted and whether most viewers will use phones or computers. Ask for aspect ratio, resolution, frame rate, duration and file format. Explain that seamless looping is the default. Use the publishing guidance below for unspecified settings.
3. **Image generation.** Will the project need generated assets? Show the host default first, then all other available tools and versions. Allow custom models, MCP, another skill or no generated assets.
4. **Background music (BGM).** Who will handle the soundtrack? Offer two options.
   1. Have the agent create a standalone track for me to hear and approve before adding it to the video.
   2. I will find and add my own music. Have the agent produce the video only.

In the brief and when troubleshooting motion camouflage, link to the verified workspace file `examples/GPT-6.3-Astra-running-dog.mp4` when available. Explain that the animal appears during playback and dissolves into texture when paused. Invite the user to describe another illusion. Keep reference audio and video outside the skill. Save trials and finished videos in their own `output/{video_title}/` folders. Examples may include storyboards and scripts.

When no requirements are supplied, end the reply with the exact example below, after all questions, reference links and available models. For an incomplete brief, ask only about missing items and optionally finish with the same example. Append nothing after it. These example settings and the horse do not establish defaults.

```text
One-line request: Make a 15-second MP4 of a galloping horse in 1:1 at 1080x1080 and 60 fps.
```

After receiving the answers, derive a short `video_title` or reuse the existing project directory. Inspect its history without writing. Summarize the effect, settings, image tool choice, soundtrack choice, title and next revision. Ask whether to make this revision and wait for explicit confirmation. Update the summary if the user changes the plan. Silence does not grant approval.

For a specific initial request, reuse stated details and carry forward unchanged settings. Only ask about gaps or conflicts that affect the result. Proceed directly if the user has already specified and requested the revision. Start new projects at v1. For existing projects use the next number above the highest revision. Explain conflicts before proceeding and preserve earlier work.

## Choose the frame and soundtrack for the platform

Include relevant recommendations under video settings. Honor explicit choices about framing, music or silence.

- Recommend **1:1**, for example **1080x1080**, for mobile feeds on X (Twitter, x.com), Douyin, TikTok and Xiaohongshu. Prefer square on desktop X as well because the reading column limits the display width. Recommend **16:9** landscape for viewing primarily on computers, for example on Bilibili (bilibili.com).
- When adapting a motion illusion to a square frame, check the bounds over the entire motion cycle. Scale the subject uniformly and extend the continuous texture above and below to preserve the head, tail and limbs.
- Keep music out of the one-line example. If the choice is unclear, ask alongside the other settings. For user-managed music, silence or video only, deliver a video without an audio track. Skip music search, generation and mixing. An explicit request to generate and add music selects option 1.
- For agent-produced music, listen to the user’s reference or the workspace AAC demos first. Follow [soundtrack production and checks](references/bgm.md) for genre, opening hook, tempo and looping. Use timbre, groove and changes in arrangement to guide the style. Do not assume electronic music or use a demo recording as the final soundtrack by default.
- **Let the user listen and approve each track before adding it to the video.** Export the full music separately, share playable files and wait. Selecting option 1 or confirming the video plan does not approve a specific recording. Submit revisions for another listen. When replacing only music, copy the original video stream into a new revision with the approved audio and preserve earlier versions.

## Discover image generation options

Identify the host and present the following defaults even if the interface does not expose the model version. They describe the skill's preferences. Report actual calls using the information returned by the tool.

| Host | Default wording |
| --- | --- |
| Codex | gpt-image-2.6 or later |
| Antigravity | Nano Banana 3 or later |
| Doubao or Doubao Work | SeeDream 5.0 Pro, SeeDream 5.5 or later |
| Other or unknown | Discover available models and let the user choose |

1. Check built-in tools, connectors, MCP, related skills and configured local models. Prefer tool descriptions, parameter enums or read-only provider listings. Never generate test images, send user assets or display secrets during discovery.
2. List **all discoverable image models and versions** by entry point. Merge duplicates and explain limits. If only the default tool is available, state whether versions can be listed or selected. Show any detected version that differs from the default. Distinguish configured defaults from verified versions.
3. Accept unlisted models, versions, MCP servers or skills. Verify availability, authorization and version selection. Explain any uncertainty and ask only for missing information. Do not substitute a model without permission. Use procedural rendering when images are unnecessary. Record the tool, known version, prompts and asset paths in the revision's source folder. Mark unavailable version details as unknown.

## Plan the output

Run [version.py](scripts/version.py) from the workspace root with a title using letters, numbers, underscores or hyphens.

```powershell
& $py -B "$s/version.py" "$title"
```

This only reports the next available revision. After confirmation set `$rev` to the approved revision, such as `v2`, and reserve it once. Reconfirm if the revision has changed.

```powershell
& $py -B "$s/version.py" "$title" --reserve "$rev"
```

Keep all generated files inside `output/{video_title}/`. Reservation creates the revision's source directory. Create the others as needed and use appropriate extensions.

| Contents | Relative path |
| --- | --- |
| Revision history, skill invocation prompts and reproduction steps | `README.md` |
| Finished video | `{video_title}-vN.mp4` |
| Images, textures, models and audio | `assets/vN/` |
| Reproducible scripts, settings, seeds and dependencies | `source/vN/` |
| Trials, keyframes, diagnostics and checks | `analysis/vN/` |

Preserve scripts and inputs per revision. Copy earlier scripts before editing. Record the source revision of any reused read-only asset. Keep templates and completed revisions intact. Resume interrupted work in its existing unfinished revision. Check for conflicts if a movie already exists.

### Save the prompt and reproduction steps

After reserving a revision, create or update the project index in `output/README.md`. Link to `output/{video_title}/README.md` and append a section there for this revision. Preserve earlier prompts and changes. Update both statuses when submitting or revising a storyboard and when delivering the movie. Resume a pending review under the same number without reserving it again.

1. Save a self-contained invocation prompt in a Markdown `text` block starting with `$optical-illusion-video-en`. Keep the user's essential wording and spell out inherited specifications, action, timing, reference paths, image generation preferences, review gates and confirmed changes. Identify reconstructed prompts and production choices. Expand references such as “same as before”. Remove credentials and unrelated private information.
2. Outside the prompt, document relative paths, source entry points, required inputs and origins, dependencies, seeds, key settings, the actual image tool or procedural method, and reproduction and verification commands from the workspace root. Distinguish creating a variation from rebuilding with archived scripts. For storyboard-only delivery, list the storyboard commands and pending decisions. Keep the status at review until the movie is complete.
3. Follow the host repository's Git conventions for the index, project READMEs, versioned source, small required parameter files and selected boards. Check ignore rules and the file list for missing inputs on a fresh checkout. Document access and redistribution rights for irreplaceable assets. Keep movies, trials, frame sequences, caches and routine diagnostics local by default. Link to tracked files and use relative path text for local artifacts. Include the project README in the handoff.

## Default to seamless loops

Design all effects for continuous replay unless the user specifies otherwise. During preprocessing, compute `N = exact fps × seconds` and check whether it is an integer. Pass independent periods in frames to [plan_loop.py](scripts/plan_loop.py), for example `& $py -B "$s/plan_loop.py" --seconds 15 --fps 60 --period 168.8`. It accepts fractional rates and multiple periods. It checks timing only. Measured periods are estimates. Keep coupled bones on a common clock.

1. Inspect trajectories, an untextured storyboard or an authorized preview. Check primary and secondary motion, camera, particles, background and sound. Preserve random element identities and phases. Scroll by whole repeats of a seamless texture. Check that any return motion looks natural. While storyboard approval is pending, defer texture binding and all video trials.
2. If preprocessing or a preview reveals a seam, explain the conflict and offer a suitable duration at the original speed and a whole-cycle plan at the requested duration. Give cycle counts, periods and the percentage rate change. For fractional frame counts, give adjacent feasible durations. If both speed and duration must stay fixed, explain the seam and ask whether to keep a non-looping cut. Wait for the decision before changing settings. Record it in the project README and honor it on subsequent runs.
3. Encode only `0…N−1`. Evaluate virtual frame N with the same equations. Compare its pose and pixels with frame zero and check velocity through the join. Never append a duplicate first frame. After decoding, compare last-to-first displacement and brightness change with typical adjacent frames at the same phase. Inspect sound continuity and play the end followed by the start. Format checks alone cannot establish continuity.

The [running dog v2–v5 study](references/running-dog.md) uses one [storyboard](examples/vanishing-dog-v4/rig-board.png) for [v4 layered materials](examples/vanishing-dog-v4/encode.py) and [v5 chisel strokes](examples/vanishing-dog-v5/encode.py). Align the background to inspect silhouettes and the occluded part to inspect overlaps. Compare paused grayscale steps across seams and inside a layer. Measure support and swing separately before tuning independent scroll. If raw frames close but decoding reveals a seam, check keyframe alignment with the action cycle.

The [v5 horse](references/gallop-v5.md) adds a [layered storyboard](examples/vanishing-gallop-v5/rig-board.png) and [contact texture selection](examples/vanishing-gallop-v5/render.py). For small features, measure slip relative to the background during contact. Match local luminance and contrast before choosing a patch with detail in the slip direction. Keep this patch fixed for the entire cycle. Check static seams separately from motion.

## Build the animation

Write one sentence defining success, specifying what changes in the frames, what stays invariant and what the viewer should perceive. Measure reference timing, tonal range, scale and trajectories. Distinguish observations from inferred production techniques.

- **Articulated motion and camouflage.** Read [skeletons and local textures](references/skeletal-animation.md). For fixed lengths, contact or grip, follow the [v4 inverse kinematics workflow](references/gallop-v4.md). Generate a [storyboard](examples/vanishing-gallop-v4/rig-board.png) from the actual pose function. Inspect it and test lengths, contacts, angles and the loop frame by frame. Fix the rig before binding persistent texture elements to each segment. For disappearance on pause, match foreground and background color, density, size, orientation distribution and sharpness. Relative motion reveals the subject. Single rigid bodies can use one transform.
- **Apparent motion, aliasing and rotation reversal.** Compute the phase increment at the target frame rate. Account for rotational symmetry. Test normal playback and frame skipping. Avoid interpolation or frame rate conversions that alter the illusion.
- **Perspective, size and occlusion.** Keep a fixed reference. Check world dimensions and projected sizes separately. Design occlusion and camera position around the target viewpoint. Keep comparison frames.
- **Color, brightness and contrast.** Identify the identical patches, brightness values or spacings and their changing surroundings. Resample after decoding to catch color space, range and compression changes.
- **Other effects.** Choose tests based on the intended perceptual mechanism. Generate external assets only as needed using the chosen tool. Check motion and composition, render a short trial, then the full video.

### Motion checks from the first revision

1. Measure the subject period, contact velocity, background displacement and subject scale separately. Report both frames and seconds. Normalize by displayed subject size across resolutions. For original speed use continuous phase `(frame_index / frames_per_cycle) % 1` with a fractional period if needed.
2. Start articulated subjects with fixed-length chains, plausible bend directions and any required contacts. Mark near and far sides, overlaps and secondary motion. Inspect extremes and crossings. If the user requests storyboard approval, deliver only the board, diagnostics and plan. Wait for explicit confirmation before binding textures or rendering any trial or final video. Resume the same revision with the approved pose function.
3. For random strokes, sample the reference and an existing render with [profile_texture.py](scripts/profile_texture.py). Run `& $py -B "$s/profile_texture.py" $reference $movie --every 30` and omit `$movie` when only the reference is available. Compare grayscale percentiles, contrast and mean RGB. `half_width_px` measures the lag at which mean horizontal and vertical autocorrelation falls to half. It approximates texture scale and does not directly measure stroke thickness. Match viewing scale and exclude subtitles, letterboxing and unrelated regions.
4. After any required approval, test one cycle. Check for thin limbs, feet and tail tips disappearing when their velocity matches the background. Keep physical contacts intact and adjust an independent background speed if necessary. Compare paused frames, background-aligned differences and phase-matched reference poses side by side. Record improvements and remaining differences.

## Verify and deliver

Use [verify.py](scripts/verify.py) with FFmpeg and ffprobe on PATH. Supply the expected dimensions, precise frame rate and duration. It checks stream dimensions, average frame rate, decoded frame count and duration, and fully decodes the video. Check the container, sound, loop seam and special constraints separately.

```powershell
& $py -B "$s/verify.py" "$movie" --size "${width}x${height}" --fps "$fps" --seconds "$seconds"
```

Test under the requested playback conditions. Compare several stills and consecutive frames for motion camouflage. For approximately translating backgrounds, run [analyze.py](scripts/analyze.py) with `--frame` and `--diagnostic` using OpenCV and NumPy. Compare textures in the same bone's local coordinates, excluding occlusion. Test other illusions against their own success criteria.

Link the movie and revision directory. Summarize changes, actual settings and verification limits. State when evaluation used decoding and frame analysis alone. If the effect is weak, align adjacent frames of the original dog clip and compare subject motion, background speed and paused frames. Check seams and occlusion against the [v5 pose solver](examples/vanishing-gallop-v5/horse.py) and [renderer](examples/vanishing-gallop-v5/render.py). Give users specific things to look for and links for comparison.
