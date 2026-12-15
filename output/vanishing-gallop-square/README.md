# 消失的奔马 · 方形版

[作品索引](../README.md) · [原作 v5](../vanishing-gallop/source/v5/README.md) · [沿用分镜](../vanishing-gallop/analysis/v5/rig-board.png) · [720p 横版](../vanishing-gallop-720p/README.md)

## v1 调用提示词

```text
$optical-illusion-video
新建作品 vanishing-gallop-square，从 v1 开始。沿用 vanishing-gallop v5 的骨骼、节奏、分层笔触和配色。播放时能看见向右奔跑的马，暂停时主体融入背景。
制作 1:1、1080×1080、60 帧/秒、15 秒的无声 MP4，每轮 180 帧，连续五轮，首尾无缝。请向上下延展杂色背景并按全周期动作范围居中，保持头尾和四肢完整。
另用 ChatGPT ImageGen 为中国 15–50 岁网民制作 4:3、3:4、16:9 三张长边 1024 像素的封面。用白马、朱红日轮与深蓝背景，让后半身化作红蓝金色的斜笔触。标题为“一暂停 / 马就消失？”，分两行排，保证缩略图可读。封面与视频分开保存。
```

## 成片与复现

本地成片为 `vanishing-gallop-square-v1.mp4`。从[相机参数](source/v1/camera.json)读取种子 77 和 CRF 14，由[渲染器](../render_variant.py)调用原作 v5 的分层贴图，按 180 帧间隔插入关键帧。编码使用 H.264、yuv420p 和 BT.709。

在 1920 像素宽的画布上重新铺设 1680 像素高的连续背景，将前景下移 350 像素。从左侧第 86 像素处（从零计）取 1680×1680 画面，等比缩至 1080×1080。相机固定，覆盖全部 180 个相位。

从仓库根目录执行，系统临时目录每次渲染约需 2 GB 空间。已存在同名成片时跳过渲染。另存复现版可向渲染器传入 `--output 新路径`，并同步修改校验路径。

```powershell
$s = 'skills/optical-illusion-video/scripts'
$py = (python -B "$s/preflight.py" | ConvertFrom-Json).python
$d = 'output/vanishing-gallop-square'
$p = "$d/source/v1/camera.json"
$m = "$d/vanishing-gallop-square-v1.mp4"
if (!(Test-Path $m)) { & $py -B output/render_variant.py $p --output $m }
& $py -B "$s/verify.py" $m --size 1080x1080 --fps 60 --seconds 15
& $py -B output/check_variant.py $p --movie $m
```

已解码 900 帧。虚拟第 900 帧与首帧在编码前逐像素相同。[运动检查](../check_variant.py)补偿背景平移后，片内四次跨轮的平均绝对灰度差为 7.727、7.781、7.75、7.766，片尾接片头为 7.997。本地 `analysis/v1/motion.jpg` 左侧为暂停抽帧，右侧为运动差分。数值检查不能替代实际观看。

## 封面

与同主题另一画幅共享[三份提示词](source/v1/covers.json)。先由 ChatGPT ImageGen 生成 16:9，再分别参照横版原图重排 4:3 和 3:4。生成服务未返回具体模型版本，重新生成可能有差异。原图保存在 `output/vanishing-gallop-square/assets/v1/originals/`，每个作品的 `assets/v1/covers/` 都有三张独立 PNG。封面不占用视频帧。

```powershell
$originals = 'output/vanishing-gallop-square/assets/v1/originals'
$covers = 'output/vanishing-gallop-square/assets/v1/covers'
New-Item -ItemType Directory -Force -Path $covers | Out-Null
@{ '4x3'='1024:768'; '3x4'='768:1024'; '16x9'='1024:576' }.GetEnumerator() | ForEach-Object {
    $name = $_.Key
    if (!(Test-Path "$covers/$name.png")) {
        ffmpeg -v error -n -i "$originals/$name.png" -vf "scale=$($_.Value):flags=lanczos,setsar=1" -frames:v 1 "$covers/$name.png"
    }
}
```
