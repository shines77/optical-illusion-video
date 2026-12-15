# 奔跑的狗 · 720×1280 竖版

[作品索引](../README.md) · [原作 v5](../vanishing-dog/source/v5/README.md) · [分镜](../vanishing-dog/analysis/v5/rig-board.png) · [横版](../vanishing-dog-720p/README.md) · [方形版](../vanishing-dog-square/README.md)

## v1 调用提示词

```text
$optical-illusion-video
新建 vanishing-dog-portrait v1，保留原有横版与方形版。用 vanishing-dog v5 的步态、分层纹理和配色制作向右奔跑的狗，播放时看见主体，暂停时融入背景。
输出 720×1280、9:16、60 帧/秒、15 秒的无声 MP4。每轮 180 帧，共五轮，首尾无缝。保持主体比例，完整呈现头尾和四肢，用连续杂色纹理填满竖屏。
直接复制 vanishing-dog-720p v1 的 4:3、3:4、16:9 三张 1K 封面，保留原文件，不重新生图。
```

## 成片与复现

本地成片为 `vanishing-dog-portrait-v1.mp4`。[渲染器](../render_variant.py)调用原作 v5 的骨架和材质。制作时选择的[取景参数](source/v1/camera.json)将背景延展到 2976 像素高，原生前景下移 969 像素。从横坐标 119 起取 1674×2976 画面，等比缩至 720×1280。按 180 个相位的运动范围居中，左右最小余量约 22 像素。种子 77，H.264、BT.709、yuv420p、CRF 14，每 180 帧一个关键帧。

在仓库根目录运行，系统临时目录预留约 2 GB。视频由程序生成，无需旧成片和封面。

```powershell
$s = 'skills/optical-illusion-video/scripts'
$py = (python -B "$s/preflight.py" | ConvertFrom-Json).python
$d = 'output/vanishing-dog-portrait'
$p = "$d/source/v1/camera.json"
$m = "$d/vanishing-dog-portrait-v1.mp4"
if (!(Test-Path $m)) { & $py -B output/render_variant.py $p }
& $py -B "$s/verify.py" $m --size 720x1280 --fps 60 --seconds 15
& $py -B output/check_variant.py $p --movie $m
```

## 验收与封面

已完整解码 900 帧。编码前虚拟第 900 帧与首帧逐像素相同。[运动检查](../check_variant.py)补偿背景平移后，片内四次跨轮平均绝对灰度差为 6.009、5.806、6.006、6.167，末帧接首帧为 6.324。本地 `analysis/v1/motion.jpg` 对照静帧与运动差分，`analysis/v1/motion.json` 记录测量结果。

封面从横版原样复制，已核对 SHA-256。PNG 仅保留在本地。重新拉取后如需相同图片，请从原横版封面目录恢复。也可使用[原始提示词](../vanishing-dog-square/source/v1/covers.json)重新创作。

```powershell
$src = 'output/vanishing-dog-720p/assets/v1/covers'
$dest = 'output/vanishing-dog-portrait/assets/v1/covers'
New-Item -ItemType Directory -Force -Path $dest | Out-Null
foreach ($name in '4x3.png','3x4.png','16x9.png') {
    if (!(Test-Path "$dest/$name")) { Copy-Item -LiteralPath "$src/$name" -Destination $dest }
    if ((Get-FileHash "$src/$name").Hash -ne (Get-FileHash "$dest/$name").Hash) { throw $name }
}
```
