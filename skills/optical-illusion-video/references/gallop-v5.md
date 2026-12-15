# 奔马 v5 · 分层纹理与承重期取样

[确认版分镜](../examples/vanishing-gallop-v5/rig-board.png) · [姿态求解](../examples/vanishing-gallop-v5/horse.py) · [纹理渲染](../examples/vanishing-gallop-v5/render.py) · [奔狗 v2–v5](running-dog.md)

## 迁移到其他动作

1. 沿用 [v4 的接地约束](gallop-v4.md)，验证整轮姿态。远侧腿在躯干后，近侧腿盖住肩髋。只在摆动期错开蹄端目标，再求解定长骨链。保持接地时序、支撑轨迹与鬃尾延迟。结合最短距离和可见面积检查交叉，重点查看第 30、75、103、158 帧。
2. 把奔狗的斜切短笔触绑定到 38 张独立的局部贴图，四周各留 48 像素。在每像素 4×4 个采样点上取最前层，用 σ=2.8 像素的高斯核[平滑各层权重](../examples/vanishing-gallop-v5/coverage_mask.py)，再合成各自独立采样的纹理。外轮廓和内部重叠都这样处理。按中心保留整根笔触会产生毛刺，描边则容易暴露静态轮廓。
3. 用屏幕坐标计算支撑部件相对背景的位移。背景和承重蹄每帧分别左移 14 和 10.31 像素，差约 3.69 像素。照搬狗的 10 像素只剩约 0.31。固定用户要求的速度，在 `hoof_offset` 中先选灰度均值和标准差接近背景的区域，本例为 53 ± 2.2 和 43 ± 3。再选水平相隔 4 像素时变化较大的区域。每只蹄只选一次，全程固定。换配色或运动方向时，重测阈值、方向和间距。
4. 缓存 180 个相位的前景贡献与覆盖权重。背景在 900 帧内独立滚动 12600 像素，每轮开始放关键帧。原始虚拟帧 900 应与首帧相同，解码后再用另外四次同相位过渡检查接缝。

## 在新作品中重建

使用预检返回的解释器。将 `$src`、`$analysis` 和 `$movie` 设为已预留版本的源目录、分析目录与空闲成片路径。复制脚本以便在作品目录独立复现。用户要求审核分镜时，在第一段命令后等待确认。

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

确认后检查覆盖率，试看一轮。背景只在完整的 15 秒视频中闭合。

```powershell
& $py -B "$src/test_coverage.py"
& $py -B "$src/encode.py" "$analysis/stride.mp4" --trial
& $py -B "$src/encode.py" $movie
& $py -B "$skill/scripts/verify.py" $movie --size 1920x1080 --fps 60 --seconds 15
& $py -B "$src/check.py" $movie --json "$analysis/check.json" --diagnostic "$analysis/diagnostic.jpg"
```

## 成片对照的经验

第一轮有 162 个承重蹄样本。补偿背景后的平均绝对灰度差从 v4 的 21.76 提高到 v5 的 23.46。静帧前后景平均灰度差的绝对值从 0.732 降到 0.463。运动区域交并比分别为 0.8847 和 0.8857，整体覆盖相近。每版取 30 帧，纹理自相关半宽从 4.45 增到 5.63 像素，v5 更粗、略暗。同层内部灰度变化也减小，暂停时局部接缝仍可能显眼。实际交付要分别看正常播放和暂停效果，数值只适用于本例。
