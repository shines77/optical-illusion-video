# 消失的奔马 · 720×1280 竖版

[作品索引](../README.md) · [原作 v5](../vanishing-gallop/source/v5/README.md) · [分镜](../vanishing-gallop/analysis/v5/rig-board.png) · [横版](../vanishing-gallop-720p/README.md) · [方形版](../vanishing-gallop-square/README.md)

## v1 调用提示词

```text
$optical-illusion-video
新建 vanishing-gallop-portrait v1，保留原有横版与方形版。用 vanishing-gallop v5 的步态、分层纹理和配色制作向右奔跑的马，播放时看见主体，暂停时融入背景。
输出 720×1280、9:16、60 帧/秒、15 秒的无声 MP4。每轮 180 帧，共五轮，首尾无缝。保持主体比例，完整呈现头尾和四肢，用连续杂色纹理填满竖屏。
直接复制 vanishing-gallop-720p v1 的 4:3、3:4、16:9 三张 1K 封面，保留原文件，不重新生图。
```

## 成片与复现

本地成片为 `vanishing-gallop-portrait-v1.mp4`。[渲染器](../render_variant.py)调用原作 v5 的骨架和材质。制作时选择的[取景参数](source/v1/camera.json)将背景延展到 2976 像素高，原生前景下移 998 像素。从横坐标 89 起取 1674×2976 画面，等比缩至 720×1280。按 180 个相位的运动范围居中，左右最小余量约 29 像素。种子 77，H.264、BT.709、yuv420p、CRF 14，每 180 帧一个关键帧。

在仓库根目录运行，系统临时目录预留约 2 GB。视频由程序生成，无需旧成片和封面。

```powershell
$s = 'skills/optical-illusion-video/scripts'
$py = (python -B "$s/preflight.py" | ConvertFrom-Json).python
$d = 'output/vanishing-gallop-portrait'
$p = "$d/source/v1/camera.json"
$m = "$d/vanishing-gallop-portrait-v1.mp4"
if (!(Test-Path $m)) { & $py -B output/render_variant.py $p }
& $py -B "$s/verify.py" $m --size 720x1280 --fps 60 --seconds 15
& $py -B output/check_variant.py $p --movie $m
```

## 验收与封面

初次编码片尾到片头的运动差较片内衔接中位数高约 13%，超过 12% 容差。定稿时额外编码下一轮的 60 帧供编码器参考，在闭合关键帧组的边界直接截取前 900 帧，保留原始时长和步频。

已完整解码 900 帧。编码前虚拟第 900 帧与首帧逐像素相同。[运动检查](../check_variant.py)补偿背景平移后，片内四次跨轮平均绝对灰度差为 5.461、5.452、5.373、5.364，末帧接首帧为 5.541。本地 `analysis/v1/motion.jpg` 对照静帧与运动差分，`analysis/v1/motion.json` 记录测量结果。

封面从横版原样复制，已核对 SHA-256。PNG 仅保留在本地。重新拉取后如需相同图片，请从原横版封面目录恢复。也可使用[原始提示词](../vanishing-gallop-square/source/v1/covers.json)重新创作。

```powershell
$src = 'output/vanishing-gallop-720p/assets/v1/covers'
$dest = 'output/vanishing-gallop-portrait/assets/v1/covers'
New-Item -ItemType Directory -Force -Path $dest | Out-Null
foreach ($name in '4x3.png','3x4.png','16x9.png') {
    if (!(Test-Path "$dest/$name")) { Copy-Item -LiteralPath "$src/$name" -Destination $dest }
    if ((Get-FileHash "$src/$name").Hash -ne (Get-FileHash "$dest/$name").Hash) { throw $name }
}
```
