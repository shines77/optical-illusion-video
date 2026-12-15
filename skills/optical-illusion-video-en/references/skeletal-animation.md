# Articulated animation and local texture binding

For faint edges at contact or crossings, use the [running dog v2–v4 layer and boundary checks](running-dog.md) with the [v4 dog storyboard](../examples/vanishing-dog-v4/rig-board.png).

Use this workflow for joints, mechanical parts and segmented curves. Check the skeleton before binding textures. Use one segment for a translating rigid object and split flexible structures at their joints. Handle occlusion separately from texture identity.

## References and measurements

- Watch the [original running dog](../examples/running-dog.md) in motion and on pause. Study its pace and texture. The clip includes no source project. Its pixels alone cannot establish which rigging technique the creator used.
- The [v3 horse rig](../examples/vanishing-gallop-v3/horse.py) and [storyboard](../examples/vanishing-gallop-v3/rig-board.png) share the same coordinates. Cyan marks near limbs, orange marks far limbs and white marks the main axis and tail. Occluded joints remain visible on the board.
- Measure background speed and action period separately. Near frame 180 the reference background moves left by about 9 pixels per frame. Align neighboring frames by this displacement, smooth the absolute difference and measure when the front and rear legs repeat the same pose. One stride takes about 169 frames. Convert timing to seconds and normalize distances by frame dimensions before transferring motion to another format.

## From poses to playback

1. **Plan the motion.** Define the root, hierarchy, pivots and contacts. Generate key silhouettes and joint lines from the actual pose function. Include extremes, crossings, touchdown and release. Label the sides and ground where useful. Inspect lengths, intersections, joint flips and wraparound.
2. **Choose constraints.** Fix rigid lengths. Interpolate the root and joint angles, then compute endpoints along the hierarchy. For feet, grips and mechanical contact, use inverse kinematics to enforce targets and bend directions. Correct unreachable targets or move the root. Model foreshortening and telescoping explicitly. Use background speed to measure foot sliding only if the background represents the ground.
3. **Draw the visibility map.** Paint integer part IDs from back to front, reserving 0 for the background. Use round caps or shared cross sections to seal joints. Preserve every ID and its order even during full occlusion.
4. **Initialize once.** Use a fixed seed to generate centers, half-axis vectors, colors, widths and draw order in each segment's local space. Cover its full motion range. Match distributions across layers. Transform the same particles over time. Avoid resampling every frame or moving a single window over a bending limb.
5. **Project each segment and antialias its texture boundary.** With row vectors, a local center p, half-axis d, orthogonal rotation R and world origin o give a center `p @ R + o` and half-axis `d @ R`. Add and subtract the half-axis to get endpoints. Fill the background and each part independently, padding for stroke half-length, width and filtering. Clip and composite by visible coverage at silhouettes and internal overlaps alike. The historical horse renderer keeps entire strokes by center and can leave ragged edges. For a smooth boundary see [dog compositing](running-dog.md).
6. **Test at least one full cycle.** Fresh particles flicker. Inspect cut edges for visible seams on pause. When the subject fades during playback, check for matching velocities, incorrect occlusion or insufficient field coverage. Correlate corresponding local patches across time, excluding changed visibility. This measures texture stability. Check bone lengths and playback separately.

### Check occlusion separately

Identify the side facing the camera. A coherent trunk can share one local frame with a changing visible area as it folds. For a right-side view of a running dog, the right legs sit in front of the head and neck, followed by the trunk and the left legs. Paint in reverse order. Adapt the order to the actual viewpoint. Show hidden joints on the rig and use the visible part IDs for a separate color-coded view. Inspect both shoulders and hips during contact, crossing and collection. For a layer-only revision, compare named joints and full silhouettes frame by frame to catch unintended motion changes.

## Reusable interface

The [v3 renderer](../examples/vanishing-gallop-v3/render.py) accepts `Scene(seed, count, rig=my_pose, scroll=dx)`. A positive dx moves the field left each frame. The field wraps over the full movie. Ensure `count * dx` covers the frame width plus 40 pixels. Replace this calculation for other motions. Copy the scripts to this revision's source folder, adjust dimensions, frame rate, strokes and encoding, then call `scene.render(frame_index, phase)` to obtain BGR frames.

`my_pose(phase)` returns a 2D integer ID map and an ordered list. Item k, starting at 1, is `(unique_name, world_origin, 2x2_rotation, local_half_extents)` for ID k. Keep names and order stable, and choose extents covering the entire cycle. Replace the default horse.pose import for other subjects. Initialize each worker with the same seed and part order.

The [v3 example](../examples/vanishing-gallop-v3/horse.py) has 38 segments. Each leg has five, the trunk, neck and head have three in total, the tail has eight and the mane has seven. Textures transform rigidly, but independently interpolated joint positions allow lengths to vary. Preserve the trajectories when reproducing v3. Use [v4 contact constraints](gallop-v4.md) for new rigs. The [v4 storyboard](../examples/vanishing-gallop-v4/rig-board.png) shows the result of adding inverse kinematics, seam partitioning and full-cycle checks.

## Reproduce v3 and diagnose problems

Use the skill root `$skill` and the interpreter `$py` returned by preflight. For review only, open the workspace clip and storyboards. To render, first confirm and reserve the project revision. Set `$src`, `$analysis` and `$movie` to the new source folder, analysis folder and unused movie path. Keep all generated files outside the examples.

```powershell
$ex = Join-Path $skill 'examples/vanishing-gallop-v3'
& $py -B "$skill/scripts/analyze.py" "examples/GPT-6.3-Astra-running-dog.mp4" --frame 180 --diagnostic "$analysis/dog-motion.png"
Copy-Item -Path "$ex/*.py" -Destination $src
& $py -B "$src/storyboard.py" "$analysis/rig-board.png"
```

Inspect the storyboard and resolve any requested approval before continuing.

```powershell
& $py -B "$src/encode.py" $movie --seed 77 --cycles 5 --stride 180 --crf 15
& $py -B "$src/check.py" $movie --diagnostic "$analysis/motion.jpg"
```

The [storyboard](../examples/vanishing-gallop-v3/storyboard.py) and [diagnostics](../examples/vanishing-gallop-v3/check.py) target this rig and a 1920×1080, 60 fps, 15-second movie. Adjust sample locations, segment names, decoded frame count and motion compensation when changing the scene. Use [verify.py](../scripts/verify.py) for general format checks.
