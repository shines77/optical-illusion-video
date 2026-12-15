# Fixed bone lengths and hoof contact in v4

The [v4 storyboard](../examples/vanishing-gallop-v4/rig-board.png) samples the same moments as [v3](../examples/vanishing-gallop-v3/rig-board.png). To isolate motion changes, hold the settings constant at 1920×1080, 60 fps, 15 seconds, five cycles of 180 frames, seed 77, the original palette and 14 pixels of leftward background motion per frame.

## 1. Define fixed-length chains

In [horse.py](../examples/vanishing-gallop-v4/horse.py), `leg_chain` uses the earlier pose table for initial angles and swing-phase toe targets. Independently interpolated joint positions can stretch the segments even when the textures remain rigid.

- Derive the front and rear roots from the trunk transform. Front segment lengths are 120, 184, 160, 46 and 40 pixels. Rear lengths are 162, 196, 160, 45 and 40 pixels. Choose new proportions for other subjects.
- Divide one cycle into 16 phase units. Offset the sides by 2.2 units. The far front hoof lands at 0 and the far rear hoof at 9. Stance lasts 3.45 units in front and 3.75 behind. Measure phase relative to each hoof's own touchdown.
- Hold the sole horizontal at y = 933 during stance. The front and rear contacts start at x = 1424 and 1000, moving left 116 pixels per phase unit, about 10.31 pixels per frame. This is the ground speed in a tracking shot. The background strokes move independently to reveal the animal.
- Use cubic easing for target position and hoof angle on entry and exit. Check toe and heel after rotation. If a knee snaps after lift-off, look for overextension. This example lifts the front hoof about three frames earlier and adds up to 12 pixels of early swing clearance.

## 2. Solve the contact target

Subtract the final hoof vector and leg root from the toe target. Solve for the remaining four links. For unreachable targets keep a two-pixel margin inside full extension to avoid a singular pose. Check stance against the original target and correct the trunk or contact track when necessary.

Measure angles from vertical down. Each link contributes `L * (sin θ, cos θ)`. Sum the vectors to compute target error e. Each column of the Jacobian J is `(L cos θ, -L sin θ)`. W weights the corrections. Use damped least squares.

```text
Δθ = W Jᵀ (J W Jᵀ + λ I)⁻¹ e
```

The example solves the linear system with weights 1.4, 1, 0.75 and 1.5, damping 0.1, at most 0.22 radians per update and up to 18 iterations. Accumulate fixed-length links from the root to recover the pose. Check knee and elbow directions and ranges as well as endpoint error.

## 3. Check the board and all frames

[storyboard.py](../examples/vanishing-gallop-v4/storyboard.py) calls the production pose function to show 12 skeletons and silhouettes. Inspect extension, crossing, release, suspension and landing. Pay attention to near and far overlaps. Run [audit.py](../examples/vanishing-gallop-v4/audit.py) across all 180 frames including wraparound. Resolve anomalies before binding textures.

Check the 20 limb lengths, contact errors, angular jumps, ground penetration, silhouette connectivity, rotation matrices and local texture coverage. The example uses seven degrees per frame to flag jumps. Reassess this threshold for different speeds or frame rates.

## 4. Bind textures and animate secondary motion

Preserve particle identities and part IDs as described in [local texture binding](skeletal-animation.md). Sum the unit directions of the two adjacent segments. Use this direction to partition their shared circular joint between them. Keep each stroke whole. Alpha blending at the border can expose the silhouette. Inspect seam stability near opposing directions and extreme folding.

The tail uses an eight-link travelling wave. The mane uses seven offset tufts. Phase lag per step is 0.52 radians for the tail and 0.38 for the mane. Tune the root motion first, then distal amplitude and lag to approximate inertia while preserving the loop.

## 5. Reproduce v4

After reserving a new revision, set `$src`, `$analysis` and `$movie` to its source directory, analysis directory and unused movie path. The scripts are self-contained within the example and the preflight environment. Begin with the storyboard.

```powershell
$ex = Join-Path $skill 'examples/vanishing-gallop-v4'
Copy-Item -Path "$ex/*.py" -Destination $src
& $py -B "$src/storyboard.py" "$analysis/rig-board.png"
if ($LASTEXITCODE) { throw 'Storyboard failed' }
& $py -B "$src/audit.py"
if ($LASTEXITCODE) { throw 'Correct the rig first' }
```

Review the board and per-frame checks. Honor any requested approval step before rendering, encoding and verification.

```powershell
& $py -B "$src/encode.py" $movie --seed 77 --cycles 5 --stride 180 --crf 15
if ($LASTEXITCODE) { throw 'Render failed' }
& $py -B "$skill/scripts/verify.py" $movie --size 1920x1080 --fps 60 --seconds 15
if ($LASTEXITCODE) { throw 'Video settings do not match' }
& $py -B "$src/check.py" $movie --diagnostic "$analysis/motion-analysis.jpg"
```

Compare paused frames to background-aligned differences. Inspect wraparound and local texture correlation. When changing the action or framing, adapt the [check script](../examples/vanishing-gallop-v4/check.py) sampling positions, displacement compensation, stride and frame count. Keep the movie in the project folder. Keep the original dog clip in the workspace using the [download policy](../examples/running-dog.md).

## Transferring the running dog lessons to the v5 horse

- Apply v2 timing and natural reach, then v3 single-body occlusion at the storyboard stage. Let near legs overlap the shoulder and hip while far legs stay behind the trunk. Offset swing targets smoothly, solve the chains again and compare contact positions and timings frame by frame.
- Measure closest hoof spacing and visible area together. The v5 horse storyboard increased minimum sole-center separation from 25.02 to 74.52 pixels. Five individual hoof samples still had fewer than 400 visible pixels. Keep natural crossings and inspect where the near cannon covers a far hoof.
- After storyboard approval, apply the [v4 and v5 dog techniques](running-dog.md) for material boundaries and chisel strokes. Allow extra map space for stroke ends, rotation sampling and coverage smoothing. At 10.31 pixels per frame of hoof motion, the horse's original 14-pixel scroll gives about 3.69 pixels of relative motion. The dog's 10-pixel scroll would give only 0.31. Test with the horse's own settings first. These are storyboard findings and a production plan. The v5 horse video has yet to be made.
