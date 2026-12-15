# Running dog · Occlusion and edge visibility

[Original clip](../examples/running-dog.md) · [V4 storyboard](../examples/vanishing-dog-v4/rig-board.png) · [Skeletons and texture binding](skeletal-animation.md)

Match poses by phase, then compare speeds in seconds. Motion differences after background alignment give an estimated silhouette. The original rig and layers are unknown. Apply these reconstruction techniques to subjects with contacts, overlaps or secondary motion.

## V2 · Reach and tail motion

Measure cadence, contact speed and background scroll separately. The reference stride lasts about 168.8 frames at 60 fps. Solve a fixed-length chain from shoulder to wrist with reachable targets. Allow a long reach with a slight bend at the elbow and wrist. Inspect frames around maximum extension for locking and flips. Anchor the tail to the pelvis and delay each successive link. Match the timing of the tip's peak and return before changing amplitude. Color the near and far sides separately to inspect crossings.

## V3 · Occlusion and support

Anchor torso strokes in one coordinate system. Vary the visible area as the body folds. Check for excess mass just behind the chest. With the dog's right side facing the viewer, the front-to-back order is right legs, head and neck, torso, then left legs. Inspect visible layers at crossings as well as joints. Constrain the planted toe to its ground trajectory and rotate the pad around it. Adjust an independent background without shifting contacts.

At 168.8 frames per stride, 900 frames span about 5.33 strides. The [timing planner](../scripts/plan_loop.py) offers 844 frames at the original rate (about 14.067 seconds) or five strides in 900 frames. The user chose the latter. Each stride takes 180 frames and cadence falls 6.22%. Keep the original cut and save a separate loop. Scale the background rate by 168.8/180 as well. At 10128/900 pixels per frame the strip wraps once per movie. Virtual frame 900 rendered identically to frame zero. After decoding, the mean absolute grayscale change across the join was 36.60 compared with 37.19–37.57 at equivalent internal transitions. These values are specific to this clip.

## V4 · Review the storyboard first

Use `$py` from preflight and set `$skill` to this skill's directory. Choose an unused output path for your own project to preserve earlier boards.

```powershell
$ex = "$skill/examples/vanishing-dog-v4"
& $py -B "$ex/storyboard.py" --out "output/dog-rig-study/analysis/v1"
```

The [script](../examples/vanishing-dog-v4/storyboard.py) uses the [pose function](../examples/vanishing-dog-v4/dog.py) and adjacent `swing.npz` to produce `rig-board.png` and `rig-check.json`. The 900-frame audit covers bone lengths, contact errors, layer order, connectivity, margins and pose closure. Review wrists and paws under the belly. Over F060–108 the median nearest toe distance grew from 99.71 to 106.09 pixels. Lower-leg overlap with the estimated reference silhouette fell from 0.608 to 0.594 intersection over union. The storyboard was approved. The rig-only report keeps `video_verified` false because movie verification runs separately below.

## Texture edges and self-occlusion

Align the background to inspect the foreleg silhouette. Then track the torso and align it to inspect the arc where the near hind leg overlaps it. In the original-speed v3 cut, 24.1% of foreground strokes had at least one endpoint outside the owning part over the first 169 frames, measured before compositing. Antialiasing individual strokes still leaves protruding ends. The reference author's masks and texture sources are unknown.

Use `pose(phase, mask_scale=4)` to resolve visibility at 16 positions per output pixel. The [compositor](../examples/vanishing-dog-v4/coverage_mask.py) takes the ownership map, a complete background and `sample(part_id, x, y, w, h)`. Return a fully painted BGR patch from the callback, filtering each material separately. Blend only the parts that occupy the pixel. Avoid cross-layer pigment sorting, global softening and static outlines. Run `& $py -B "$ex/test_coverage.py"` for a [flat-color check](../examples/vanishing-dog-v4/test_coverage.py) of compositing and joint positions only.

## Diagnose faint edges

1. Compensate decoded adjacent frames for background motion and compute absolute grayscale differences. Sample narrow bands of equal width inside and outside the visible paw. Exclude other limbs and heavily occluded samples. Subtract the outside mean from the inside mean for each pair and take the median by phase. Interior motion alone can overstate visibility.
2. For the first stride of the v3 loop, bands about 15 pixels wide gave 4.33 during support, 17.90 during gathering and 21.18 during swing. The planted toe moved with the background at a relative speed of only about 0.75 pixels per frame. Darkening the scene leaves that speed gap unchanged. Outlines can expose the subject when paused.
3. Keep poses, palette and timing fixed for a one-stride test. Subpixel antialiasing alone left a visible cut through strokes on pause. In v4, sum visible samples first, then smooth the coverage weights with a Gaussian kernel of sigma 2 and radius 6 output pixels. Weights sum to one, keeping the sky out of internal seams. Only the transition band mixes independently filtered maps. Recalibrate for display size and stroke scale.
4. After torso alignment, sample 8-pixel bands on both sides of the near thigh. The median motion gap across 176 first-stride samples increased from 5.55 in the v3 loop to 9.18. Support, gathering and swing increased from 4.33, 17.90 and 21.18 to 6.18, 23.61 and 26.44. In paused samples, the median mean grayscale step across internal boundaries fell from 22.94 in the hard-edge trial to 9.07. The v3 baseline was 6.44. Check enlarged stills as well as overall brightness.
5. A separate test scrolling at 10 pixels per frame strengthened support but slightly weakened gathering. The final retained the approved 11.2533 pixels per frame. Resolve material edges before considering background speed. Keep gait corrections separate.

## Rebuild the v4 movie

Use `$ex` and the unused project directory above. The example storyboard has been approved. For new commissions with a review step, wait for confirmation before running the [encoder](../examples/vanishing-dog-v4/encode.py). Use defaults to reproduce this example. For a variation, copy the example into the revision's source directory and record the brief and parameters as described in the main workflow.

```powershell
$base = "output/dog-rig-study"
$dest = "$base/analysis/v1"
$movie = "$base/dog-rig-study-v1.mp4"
& $py -B "$ex/encode.py" "$dest/stride.mp4" --trial
```

Inspect reach, support, crossings and paused frames. The trial contains only the first stride. Its background wraps over the full movie. Use `--sigma 0` with a separate filename for the hard-edge trial. After checking the effect, render the full movie.

```powershell
& $py -B "$ex/encode.py" $movie
& $py -B "$skill/scripts/verify.py" $movie --size 1920x1080 --fps 60 --seconds 15
& $py -B "$ex/check.py" $movie --json "$dest/check.json" --diagnostic "$dest/diagnostic.jpg"
```

The [renderer](../examples/vanishing-dog-v4/render.py) paints strokes on 31 local maps with seed 77. The encoder caches one stride of foreground and coverage, reusing it for five cycles against a continuously scrolling background. Allow about 2 GB of temporary disk space. The [checker](../examples/vanishing-dog-v4/check.py) targets the default render. It evaluates the virtual endpoint, decoded seam, texture tracking and paused luminance. The mean absolute grayscale change from frame 899 to frame zero was 36.38 compared with 36.81–37.21 at equivalent internal joins. Median local correlation over 12 frames was 0.998 on the lower limbs. Adapt the checks when changing the rig, seed, duration or background.

## V5 · Hold the rig fixed while tuning strokes, support and concealment

V5 reuses the [v4 storyboard](../examples/vanishing-dog-v4/rig-board.png) across all 180 phases. Keep joints, cadence, contact targets and seed fixed when testing material or background changes. Record moving boundaries and paused seams separately.

1. [Chisel strokes](../examples/vanishing-dog-v5/render.py) use offset polygon impressions. Derive width, slant and curvature from the persistent local axis. Keep repeated strokes identical across tile boundaries. Never base variation on frame number, draw order or tile index. Compare grayscale percentiles and autocorrelation half-width at the same viewing scale, then inspect enlarged tips. Half-width measured 5.73 pixels for the reference, 5.76 for v4 and 5.64 for v5. Similar values can hide different tip shapes.
2. Measure grayscale steps across silhouettes, across internal boundaries and within a single layer on paused frames. Keep 4×4 sampling and increase coverage sigma from 2 to 2.8 pixels. With the other material changes, the three first-stride statistics moved from 9.22, 9.07 and 6.20 to 7.73, 7.63 and 6.19. Steps closer to the same-layer baseline suggest fewer cues. Inspect stills as well. Overall brightness cannot establish concealment.
3. Test independent background speeds against identical strokes and contacts. The planted toe moves left by 12.004 pixels per frame. Changing scroll from 11.2533 to 10 gives a 9000-pixel wrap. From v4 to v5, the motion gap rose from 6.18 to 9.74 at support and fell from 23.61 to 22.27 under the belly and 9.18 to 8.35 at the hip. This example prioritizes support and concealment. Measure relative speeds again for each new subject. See [hoof contact](gallop-v4.md).
4. Even identical virtual endpoints can have a compressed seam. Inspect keyframes and compare the wrap with phase-matched internal joins. The [encoder](../examples/vanishing-dog-v5/encode.py) starts each stride with a keyframe at CRF 15. The compensated change at the seam was 10.10 versus 9.98–10.01 internally. Retain the original acceptance checks.

### Rebuild v5 independently

Run preflight and choose an unused output path first. This example has an approved rig. For new storyboard reviews, wait for approval before binding textures. The trial covers one stride and the background wraps only over the full 15 seconds.

```powershell
$ex5 = "$skill/examples/vanishing-dog-v5"
$base = 'output/dog-material-study'
$a = "$base/analysis/v1"
$m = "$base/dog-material-study-v1.mp4"
New-Item -ItemType Directory -Force -Path $a | Out-Null
& $py -B "$ex5/encode.py" "$a/stride.mp4" --trial
```

After reviewing the paused and moving results, render the movie. The [checker](../examples/vanishing-dog-v5/check.py) expects this example's default settings and speeds.

```powershell
& $py -B "$ex5/encode.py" $m
& $py -B "$skill/scripts/verify.py" $m --size 1920x1080 --fps 60 --seconds 15
& $py -B "$ex5/check.py" $m --json "$a/check.json" --diagnostic "$a/diagnostic.jpg"
```

For a different contact speed, see the [v5 horse study](gallop-v5.md). Recalculate the slip and test the material on the smallest visible part before changing the scroll.
