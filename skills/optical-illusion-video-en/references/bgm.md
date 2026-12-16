# Short-form soundtracks and verification

[Return to the skill](../SKILL.md)

## Decide who handles music

1. **The agent composes the music and adds it after the user listens and approves.** Follow the requested style, references and duration. Ask about genre, vocals or important actions only when needed. Use the workflow below for this choice.
2. **The user finds and adds music.** Deliver the full video without an audio track. Check its duration and visual loop. Skip music search, generation and silent audio tracks. To keep just the picture from a source with audio, use `ffmpeg -n -i input.mp4 -map 0:v:0 -c:v copy -an silent.mp4`.

A one-line visual example does not select music. Reuse any explicit choice.

## Listen before choosing a genre

Use the [shared example policy](../examples/running-dog.md) to prepare the files. Prioritize the user's current reference. The AAC files are independent listening examples. Their v1 label identifies the references, separate from the silent v1 movies and later original scores.

| Workspace file | Listening cues |
| --- | --- |
| `examples/vanishing-dog-square-v1.aac` | About 120 BPM. Short guitar-like syncopations interlock with bass. A drum fill brings in bright brass-like phrases. Listen for rests and call-and-response. |
| `examples/vanishing-gallop-square-v1.aac` | About 125 BPM. A springy bass figure answers clipped plucked notes. The arrangement thins around 7–8 seconds before the drums fill out in the second half. |

Both files are stereo AAC-LC at 44.1 kHz. Tempos are onset-based estimates and timbres are listening impressions. Compare the opening, transitions and ending for groove, bass, lead and space. Funk or disco syncopation can convey a cheerful mood. Plan a new phrase around the target duration even if the reference does not loop cleanly.

If a player cannot open AAC directly, decode a temporary WAV for listening and keep the original. Substitute the actual input and diagnostic path. State when only metadata was inspected.

```sh
ffmpeg -v error -xerror -n -i examples/vanishing-dog-square-v1.aac -c:a pcm_s16le preview.wav
```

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
| Dog v4 | 120 BPM, two pickup beats and seven bars | Syncopated guitar answered short brass phrases. The listener found v4 only fair and slightly preferred v3. |
| Horse v4 | 128 BPM, 32 beats, eight bars | Plucked bass led into a full drum groove at 7.5 seconds. The listener found both v3 and v4 acceptable. |
| Dog v5 | 120 BPM, 30 beats | Shorter brass releases left room for guitar and snare. The listener approved take 03. |
| Horse v5 | 128 BPM, eight bars | Muted and popped notes alternate before the full kit enters at 7.5 seconds. The listener approved take 02. |

The listener felt both v4 scores still sounded quite different from their AAC references. Ask separately whether the listener likes the music and how close it sounds to the reference. Even when tempo, instruments and structure align, compare the melody, timbre, accents and space by ear.

For synthesis, derive sample positions from absolute beats to prevent cumulative rounding errors. At 48 kHz, 15 seconds contain 720,000 samples per channel. Wrap releases, delays and reverb tails into the opening. Briefly duck the bass and accompaniment under the kick, leaving the kick itself unaffected. Check the hook, bass and drums in mono for phone playback.

## Share standalone music for review

1. Export a full-length stereo WAV matching the video duration under the project's `assets/vN/`, for example `bgm-01.wav`. If an older script automatically muxes the MP4 after rendering music, separate these steps in the new revision. Run only the audio export during review.
2. Listen to the whole track alongside the reference. Check the opening, transitions and loop point. Share playable audio links labeled by project and take, with a brief account of audible differences. If you cannot listen, disclose that limitation and still provide the audio for review.
3. **Stop here and wait for the user to approve a specific track for each video.** Keep previous takes, save revisions as `bgm-02.wav` and so on, and submit them for another listen. Record the selected filename and use that exact file to avoid changes from regeneration.

For both v5 tracks, broad frequency levels helped balance the mix against the demos. The scores use synthesized sounds without excerpts from the recordings. Save the SHA-256 of each approved WAV and check it immediately before muxing. Resume the same revision. If the file changed, locate the approved take or request another listen.

## Mux and verify after approval

Replace `bgm.wav` below with the path to the approved take. The inputs have equal lengths and start at zero. Choose a new output revision. If dialogue or effects must survive, mix those stems first. This example selects only the picture and new soundtrack.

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
