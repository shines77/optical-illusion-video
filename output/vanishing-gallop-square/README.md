# 消失的奔马 · 方形版

[作品索引](../README.md) · [原作 v5](../vanishing-gallop/source/v5/README.md) · [沿用分镜](../vanishing-gallop/analysis/v5/rig-board.png) · [720p 横版](../vanishing-gallop-720p/README.md)

## v5 配乐《踏拍疾行》

```text
$optical-illusion-video
为 vanishing-gallop-square 的 1:1 方形视频制作 v5 配乐。沿用 1080x1080、60 帧/秒、15 秒的循环画面。

尽量接近 examples/vanishing-gallop-square-v1.aac 的听感，先单独生成完整音乐给我试听，等我确认后再合成到视频中。
```

128 BPM，8 小节。参考曲约 125 BPM，稍提速以便整轮循环。低音闷拨和高八度弹拨交替，第四小节后半收住底鼓，第 7.5 秒加入拍手、踩镲和哇音吉他。种子 205。根据参考的频段电平调整混音，未使用原录音片段。

[参考音频](../../examples/vanishing-gallop-square-v1.aac) · [确认版乐谱](source/v5/score.py) · [试听导出](../preview_music.py) · [基础音频函数](../soundtrack.py)

从仓库根目录运行。仅需 Python 和 NumPy，无需视频或示例文件。已有同名音频时保留原件。

```powershell
$d = 'output/vanishing-gallop-square'
if (!(Test-Path "$d/assets/v5/bgm-02.wav")) { python -B "$d/source/v5/score.py" }
Get-FileHash -Algorithm SHA256 "$d/assets/v5/bgm-02.wav"
```

本地试听文件 `assets/v5/bgm-02.wav` 为 48 kHz、16 位双声道 WAV，每声道 720000 个采样。已试听全曲与首尾衔接，综合响度 −12.2 LUFS，真峰值 −1.9 dBTP。当前文件 SHA-256 为 `18f21f721922a1cb6c23f977613884ead1429bb8055fce6e8e75a8beb8f4238d`。

用户确认采用 `bgm-02.wav`。在仓库根目录完成依赖预检后运行以下命令。校验值对应本地确认的原件，如重新合成的 WAV 因环境不同而不一致，请先复核音频。已有成片时跳过封装。

```powershell
$d = 'output/vanishing-gallop-square'
$wav = "$d/assets/v5/bgm-02.wav"
$m = "$d/vanishing-gallop-square-v5.mp4"
if ((Get-FileHash -LiteralPath $wav -Algorithm SHA256 -ErrorAction Stop).Hash -ne '18f21f721922a1cb6c23f977613884ead1429bb8055fce6e8e75a8beb8f4238d') { throw "WAV hash mismatch" }
if (!(Test-Path "$d/vanishing-gallop-square-v1.mp4")) { python -B output/render_variant.py "$d/source/v1/camera.json" }
if (!(Test-Path $m)) {
    ffmpeg -v error -n -i "$d/vanishing-gallop-square-v1.mp4" -i $wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 256k -movflags +faststart $m
    if ($LASTEXITCODE) { throw "Mux failed" }
}
python -B skills/optical-illusion-video/scripts/verify.py $m --size 1080x1080 --fps 60 --seconds 15
if ($LASTEXITCODE) { throw "Video verification failed" }
python -B -c "import sys; from pathlib import Path; sys.path.insert(0, 'output'); from soundtrack import check; check(Path('$d'), 'v5')"
if ($LASTEXITCODE) { throw "Audio verification failed" }
```

成片 `vanishing-gallop-square-v5.mp4` 已完整解码。1080×1080、60 fps、900 帧，H.264 视频流哈希与 v1 一致。音视频均从零开始、持续 15 秒。双声道 AAC 采样率为 48 kHz，综合响度 −12.2 LUFS，真峰值 −1.9 dBTP。已试听编码后首尾衔接，检查记录见本地 `analysis/v5/audio.json`。

## v4 原创放克配乐《踏风回弹》

```text
$optical-illusion-video
把 vanishing-gallop-square 的方形视频迭代到 v4，保持 1080x1080、60 帧/秒、15 秒，保留原画面、步态、循环及全部历史版本。

配乐方式选 1，由 Agent 创作并合成。参考 examples/vanishing-gallop-square-v1.aac 的配器、律动和段落变化，先用弹拨贝斯带动节奏，后半段再加入完整鼓组。
```

参考曲约为 125 BPM。为让八个四拍小节正好循环 15 秒，采用 128 BPM。前半段突出贝斯的八度跳进，第四小节第一拍后收掉底鼓。第 7.5 秒加入拍手、踩镲、低音和切分吉他。随机种子为 241。所有音色均由脚本合成，未采样参考录音。

[参考音频](../../examples/vanishing-gallop-square-v1.aac) · [乐谱](source/v4/score.py) · [音色与混音](../groove.py) · [合成与验收](../soundtrack.py) · [配乐方法](../../skills/optical-illusion-video/references/bgm.md)

本地视频为 `vanishing-gallop-square-v4.mp4`，配乐为 `assets/v4/bgm.wav`。从仓库根目录运行以下命令。合成只需 v1 无声画面和脚本，已有成片会跳过生成并直接验收。

```powershell
$s = 'skills/optical-illusion-video/scripts'
$py = (python -B "$s/preflight.py" | ConvertFrom-Json).python
$d = 'output/vanishing-gallop-square'
if (!(Test-Path "$d/vanishing-gallop-square-v1.mp4")) { & $py -B output/render_variant.py "$d/source/v1/camera.json" }
$m = "$d/vanishing-gallop-square-v4.mp4"
if (!(Test-Path $m)) { & $py -B "$d/source/v4/score.py" }
& $py -B "$s/verify.py" $m --size 1080x1080 --fps 60 --seconds 15
ffmpeg -hide_banner -i $m -vn -af ebur128=peak=true -f null -
```

已完整解码 900 帧，视频流哈希与 v1 至 v3 一致。音视频均从零开始、持续 15 秒，音频为 48 kHz 双声道 AAC。综合响度 −12.6 LUFS，真峰值 −1.6 dBTP。已试听单声道混音和首尾衔接。视频流哈希和音轨信息见本地 `analysis/v4/audio.json`。

## v3 原创电子舞曲《极速升空》

```text
$optical-illusion-video
把 vanishing-gallop-square 的方形视频迭代到 v3，保留 v1 画面与 v2 历史版本。规格为 1080x1080、60 帧/秒、15 秒，保持原有步态和循环。

配乐方式选 1，由 Agent 创作并合成。参考经典欧美短视频电子舞曲的听感，开头直接进主旋律，欢快、有律动。两条视频用不同的旋律、音色和节奏。
```

制作时选择 Eurodance（144 BPM、4/4 拍、9 小节）。主奏用八度叠加的合成器，反拍低音与四拍底鼓交错，第九小节收掉底鼓，用鼓花和琶音引回开头。种子 312。以整段 15 秒为乐句循环，保留五轮原始步态。无外部采样或歌曲录音。

[乐谱](source/v3/score.py) · [电子音色与混音](../dance.py) · [音画合成与验收](../soundtrack.py) · [配乐方法](../../skills/optical-illusion-video/references/bgm.md)

本地视频为 `vanishing-gallop-square-v3.mp4`，配乐为 `assets/v3/bgm.wav`。从仓库根目录运行。仅需 v1 无声画面，无需 v2 音轨。脚本拒绝覆盖已有素材。

```powershell
$s = 'skills/optical-illusion-video/scripts'
$py = (python -B "$s/preflight.py" | ConvertFrom-Json).python
$d = 'output/vanishing-gallop-square'
if (!(Test-Path "$d/vanishing-gallop-square-v1.mp4")) { & $py -B output/render_variant.py "$d/source/v1/camera.json" }
$m = "$d/vanishing-gallop-square-v3.mp4"
if (!(Test-Path $m)) { & $py -B "$d/source/v3/score.py" }
& $py -B "$s/verify.py" $m --size 1080x1080 --fps 60 --seconds 15
ffmpeg -hide_banner -i $m -vn -af ebur128=peak=true -f null -
```

已完整解码 900 帧，视频流哈希与 v1 相同。音视频均从零开始、持续 15 秒，音频为 48 kHz 双声道 AAC。综合响度 −12.1 LUFS，真峰值 −2.1 dBTP。已试听单声道折叠和首尾衔接，测量结果见本地 `analysis/v3/audio.json`。

## v2 原创配乐《逐风》

```text
$optical-illusion-video
为 vanishing-gallop-square 的 1:1 方形 v1 加入欢快、节奏鲜明的原创背景音乐，另存为 v2。与另一条奔狗视频使用不同的曲子。保留 v1 画面、1080x1080、60 帧/秒、15 秒和五轮步态。音画首尾连贯，保留原片。
```

[乐谱](source/v2/score.py)使用 D 大调、160 BPM、4/4 拍。钢琴主奏，弦乐铺底，低音、底鼓和军鼓推动节奏。每轮 8 拍，按四蹄接地相位加木质敲击。全曲 10 小节。[共用脚本](../soundtrack.py)用 NumPy 合成立体声，把余音和混响接回开头，不需要外部音源。曲名、节拍和编曲为本次制作选择。

本地成片为 `vanishing-gallop-square-v2.mp4`，独立配乐为 `assets/v2/bgm.wav`。在仓库根目录运行。脚本保留已有文件，重建时请使用空闲的输出路径或干净的工作区。

```powershell
$s = 'skills/optical-illusion-video/scripts'
$py = (python -B "$s/preflight.py" | ConvertFrom-Json).python
$d = 'output/vanishing-gallop-square'
if (!(Test-Path "$d/vanishing-gallop-square-v1.mp4")) { & $py -B output/render_variant.py "$d/source/v1/camera.json" }
$m = "$d/vanishing-gallop-square-v2.mp4"
if (!(Test-Path $m)) { & $py -B "$d/source/v2/score.py" }
& $py -B "$s/verify.py" $m --size 1080x1080 --fps 60 --seconds 15
ffmpeg -hide_banner -i $m -vn -af ebur128=peak=true -f null -
```

成片的 H.264 视频流与 v1 的 SHA-256 一致。完整解码 900 帧，AAC 立体声为 48 kHz，音视频均从 0 秒开始，时长均为 15 秒。综合响度 −11.6 LUFS，真峰值 −2.1 dBTP。已检查片尾接片头的节奏以及解码后的采样跳变，测量记录在本地 `analysis/v2/audio.json`。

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
