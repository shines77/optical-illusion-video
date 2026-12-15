# Galloping horse v5 · layered textures and contact

[Approved board](../examples/vanishing-gallop-v5/rig-board.png) · [Pose solver](../examples/vanishing-gallop-v5/horse.py) · [Materials](../examples/vanishing-gallop-v5/render.py) · [Running dog v2–v5](running-dog.md)

## Adapting the method

1. Keep the [v4 constraints](gallop-v4.md) and audit the entire stride. Draw the far limbs behind the torso and the near limbs over the shoulder and hip. Separate swinging hooves before solving the fixed-length chains. Keep contact timing, the planted path and the mane and tail delays. Check visible area and closest approach at crossings, especially frames 30, 75, 103 and 158.
2. Use the dog’s chisel strokes in 38 independent local maps. Allow 48 pixels around each part. Resolve the frontmost owner at 4×4 subpixel positions. [Smooth coverage weights](../examples/vanishing-gallop-v5/coverage_mask.py) with a 2.8 px Gaussian sigma before combining the independently sampled materials. Apply the same operation at internal overlaps and outer contours. Avoid stroke clipping by center and outlines that reveal the pose on pause.
3. Compute contact slip in screen coordinates. The background moves 14 px left per frame and a planted hoof moves 10.31 px left. The difference is 3.69 px. A 10 px dog background would leave just 0.31 px. Keep the requested speed. In `hoof_offset`, first select patches near the background mean and standard deviation (53 ± 2.2 and 43 ± 3). Favor horizontal variation over four pixels. Bind the chosen offset once per hoof. Retune the thresholds, axis and distance for a different palette or motion.
4. Cache foreground contributions and coverage for 180 poses. Advance the background independently through 12,600 pixels in 900 frames. Place keyframes at stride boundaries. Check virtual frame 900 against frame zero and the decoded wrap against four internal joins.

## Rebuild in a new project

Use the interpreter from preflight. Set `$src`, `$analysis` and `$movie` to the reserved revision's source folder, analysis folder and unused output path. Copy the example scripts so the project remains reproducible. Review the board before production when requested.

```powershell
$ex = Join-Path $skill 'examples/vanishing-gallop-v5'
New-Item -ItemType Directory -Force -Path $src,$analysis | Out-Null
Get-ChildItem -LiteralPath $ex -Filter '*.py' | ForEach-Object {
    if (Test-Path -LiteralPath (Join-Path $src $_.Name)) { throw "Source file already exists" }
    Copy-Item -LiteralPath $_.FullName -Destination $src
}
& $py -B "$src/storyboard.py" "$analysis/rig-board.png"
& $py -B "$src/audit.py"
```

After approval, check coverage and preview one stride. The background wraps only in the full 15-second movie.

```powershell
& $py -B "$src/test_coverage.py"
& $py -B "$src/encode.py" "$analysis/stride.mp4" --trial
& $py -B "$src/encode.py" $movie
& $py -B "$skill/scripts/verify.py" $movie --size 1920x1080 --fps 60 --seconds 15
& $py -B "$src/check.py" $movie --json "$analysis/check.json" --diagnostic "$analysis/diagnostic.jpg"
```

## What the comparison showed

The first stride had 162 planted hoof observations. Mean absolute luma change after compensating for background motion rose from 21.76 in v4 to 23.46 in v5. The mean absolute gap between foreground and background luma fell from 0.732 to 0.463. Motion mask IoU stayed close at 0.8847 and 0.8857. Across 30 frames the texture autocorrelation half-width increased from 4.45 to 5.63 pixels. V5 looks coarser and slightly darker. Local seams can still show on pause because within-layer variation decreased. Check the actual video at normal speed and on pause. These measurements are specific to the example.
