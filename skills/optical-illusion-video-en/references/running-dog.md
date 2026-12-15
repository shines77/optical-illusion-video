# Running dog · Occlusion and edge visibility

[Original clip](../examples/running-dog.mp4) · [V4 storyboard](../examples/vanishing-dog-v4/rig-board.png) · [Skeletons and texture binding](skeletal-animation.md)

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

The [script](../examples/vanishing-dog-v4/storyboard.py) uses the [pose function](../examples/vanishing-dog-v4/dog.py) and adjacent `swing.npz` to produce `rig-board.png` and `rig-check.json`. The 900-frame audit covers bone lengths, contact errors, layer order, connectivity, margins and pose closure. Review wrists and paws under the belly. Over F060–108 the median nearest toe distance grew from 99.71 to 106.09 pixels. Lower-leg overlap with the estimated reference silhouette fell from 0.608 to 0.594 intersection over union. Approval is pending and `video_verified` remains false.

## Texture edges and self-occlusion

Align the background to inspect the foreleg silhouette. Then track the torso and align it to inspect the arc where the near hind leg overlaps it. In the original-speed v3 cut, 24.1% of foreground strokes had at least one endpoint outside the owning part over the first 169 frames, measured before compositing. Antialiasing individual strokes still leaves protruding ends. The reference author's masks and texture sources are unknown.

Use `pose(phase, mask_scale=4)` to resolve visibility at 16 positions per output pixel. The [compositor](../examples/vanishing-dog-v4/coverage_mask.py) takes the ownership map, a complete background and `sample(part_id, x, y, w, h)`. Return a fully painted BGR patch from the callback, filtering each material separately. Blend only the parts that occupy the pixel. Avoid cross-layer pigment sorting, global softening and static outlines. Run `& $py -B "$ex/test_coverage.py"` for a [flat-color check](../examples/vanishing-dog-v4/test_coverage.py) of compositing and joint positions only.

## Diagnose faint edges

1. Compensate decoded adjacent frames for background motion and compute absolute grayscale differences. Sample narrow bands of equal width inside and outside the visible paw. Exclude other limbs and heavily occluded samples. Subtract the outside mean from the inside mean for each pair and take the median by phase. Interior motion alone can overstate visibility.
2. For the first stride of the v3 loop, bands about 15 pixels wide gave 4.33 during support, 17.90 during gathering and 21.18 during swing. The planted toe moved with the background at a relative speed of only about 0.75 pixels per frame. Darkening the scene leaves that speed gap unchanged. Outlines can expose the subject when paused.
3. After approval, test one stride with the pose, seed, palette, strokes and background speed fixed. Change only edge compositing. Inspect paused concealment, moving silhouettes and self-occlusion. If support still fades, test a separate background scrolling left at 10 pixels per frame (9000-pixel wrap over the full clip). These options have yet to be tested in a v4 movie.
