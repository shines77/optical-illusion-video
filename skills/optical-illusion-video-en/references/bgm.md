# Short-form soundtracks and verification

[Return to the skill](../SKILL.md)

## Decide who handles music

1. **The agent composes and mixes the music.** Follow the requested style, references, duration and review points. Ask about genre, vocals or important actions only when needed. Use the workflow below for this choice.
2. **The user finds and adds music.** Deliver the full video without an audio track. Check its duration and visual loop. Skip music search, generation and silent audio tracks. To keep just the picture from a source with audio, use `ffmpeg -n -i input.mp4 -map 0:v:0 -c:v copy -an silent.mp4`.

A one-line visual example does not select music. Reuse any explicit choice.

## Start with a two-bar hook

- Identify the sound first. A lilting waltz and four-on-the-floor dance pop can both feel cheerful. For a short Western dance-pop clip, introduce drums, bass and a singable hook immediately. Repeat the rhythm with a change in register or ending. Matching every footfall alone may miss the requested style.
- Use an available music tool or write a score and synthesize the instruments. Record the source, tool, key, meter, tempo, score or prompt and seed. Describe original music accurately without claiming it is a chart recording.
- For distinct tracks, change the melody, harmony, bass rhythm, lead timbre and arrangement. Mute the drums and check whether the melodies are still easy to tell apart.

## Groove and loop

Use `beats = seconds × BPM / 60`. A bar of 4/4 has four beats. Align accents with key actions or close the musical phrase over the whole clip. Preserve the animation speed.

| Square example | Arrangement for 15 seconds | Practical lesson |
| --- | --- | --- |
| Dog and horse v2 | 120 BPM in 3/4 and 160 BPM in 4/4, six and eight beats per three-second stride | Wooden hits emphasized contact. The listener wanted a more recognizable electronic dance sound. |
| Dog v3 | 128 BPM, 32 beats, eight bars | Disco house with syncopated bass, chord stabs, a vowel-like formant lead and a higher answer in the second half. |
| Horse v3 | 144 BPM, 36 beats, nine bars | Eurodance with offbeat bass, octave doubles and a wide detuned synth stack. A one-bar drum fill leads eight bars of melody back to the start. |

For synthesis, derive sample positions from absolute beats to prevent cumulative rounding errors. At 48 kHz, 15 seconds contain 720,000 samples per channel. Wrap releases, delays and reverb tails into the opening. Briefly duck the bass and accompaniment under the kick, leaving the kick itself unaffected. Check the hook, bass and drums in mono for phone playback.

## Mux and verify

Prepare a stereo WAV matching the video duration. The inputs below have equal lengths and start at zero. Substitute real project paths and choose a new output revision. If dialogue or effects must survive, mix those stems first. This example selects only the picture and new soundtrack.

```sh
ffmpeg -v error -n -i silent.mp4 -i bgm.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 256k -movflags +faststart final.mp4
```

```sh
ffprobe -v error -show_entries stream=codec_name,start_time,duration,width,height,avg_frame_rate,sample_rate,channels -of json final.mp4
ffmpeg -v error -xerror -i final.mp4 -map 0:v:0 -map 0:a:0 -f null -
ffmpeg -hide_banner -i final.mp4 -vn -af ebur128=peak=true -f null -
ffmpeg -v error -i silent.mp4 -map 0:v:0 -c:v copy -f hash -hash sha256 -
ffmpeg -v error -i final.mp4 -map 0:v:0 -c:v copy -f hash -hash sha256 -
```

- Compare the two video stream hashes. Verify dimensions, frame rate, decoded frame count, audio and video start times and duration. Resolve length mismatches in the arrangement to keep the full picture. Run [verify.py](../scripts/verify.py) for video specifications.
- Measure integrated loudness and true peak after decoding. Leave headroom and lower the master if encoding raises the peaks too far. Listen across the wrap for clicks, cut tails, gaps and drift. Watch on mute to verify the illusion. Disclose when only numerical checks ran.
- Save scores or scripts under `source/vN/`, music under `assets/vN/` and reports under `analysis/vN/`. Record the choice, style, source and reproduction steps in the project README. Preserve prior revisions.
