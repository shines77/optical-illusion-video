# 奔跑的狗

[作品索引](../README.md) · [原始参考片](../../examples/GPT-6.3-Astra-running-dog.mp4) · [中文技能](../../skills/optical-illusion-video/SKILL.md)

侧面向右奔跑的狗，播放时显形，暂停时融入杂色。所有版本均以 16:9、1920×1080、60 fps、15 秒、900 帧、无声 H.264 MP4 为目标。图形由程序生成，无需生图服务。已完成版本的种子均为 77。

| 源码与说明 | 状态 | 每轮帧数 | 参考图与变化 |
| --- | --- | ---: | --- |
| [v1](source/v1/README.md) | 已完成 | 180 | [分镜](analysis/v1/rig-board.png)，沿用奔马 v4 纹理，五轮循环 |
| [v2](source/v2/README.md) | 已完成 | 168.8 | [分镜](analysis/v2/rig-board.png)，自然伸肘，校准步频、尾巴和笔触 |
| [v3](source/v3/README.md) | 已完成 | 168.8 | [分镜](analysis/v3/rig-board.png) · [分层图](analysis/v3/layers.png)，整体躯干、掌面滚动和笔触混色 |
| [v3 循环修订](source/v3/README.md) | 已完成 | 180 | 5 轮，背景和动作一起闭合，原片保留 |
| [v4](source/v4/README.md) | 已完成 | 180 | [分镜](analysis/v4/rig-board.png) · [三列对照](analysis/v4/layers.png)，调整腹下爪尖间距，独立贴图与平滑遮挡 |
| [v5](source/v5/README.md) | 已完成 | 180 | [复用 v4 分镜](analysis/v5/rig-board.png)，斜切笔触、承重显形和静帧接缝 |

## 调用技能的提示词

以下按历史要求与实际制作参数整理。单独复制一段到新工作区时，请提供同路径的原始参考片。已有同名版本时，复现用脚本，新创作用新版本号。

### v1

```text
$optical-illusion-video
参考 examples/GPT-6.3-Astra-running-dog.mp4 制作 vanishing-dog v1，播放时能看见向右奔跑的狗，暂停后只剩彩色短笔触。沿用奔马 v4 的深底蓝红金配色、种子 77 和局部骨段纹理，背景每帧左移 14 像素。1920×1080、60 帧/秒、15 秒、无声 MP4，180 帧一轮，循环 5 轮。先给出骨骼分镜，确认后再制作视频并和原片对比。
```

### v2

```text
$optical-illusion-video
制作 vanishing-dog v2，参考 examples/GPT-6.3-Astra-running-dog.mp4 的步频、四肢、摆尾与杂色粗细和深浅。前摆时前腿充分伸展，肘腕保留自然弧度。先审骨骼分镜，确认后再绑定固定笔触。每轮 168.8 帧，脚爪接地时每帧向左移动 12.8 像素，背景每帧左移 12 像素，种子 77。优先原速，允许首尾不同相位。输出 1920×1080、60 帧/秒、15 秒的无声 MP4，暂停时只见杂色。完成后与原片原速并排对比，保留历史版本。
```

### v3

```text
$optical-illusion-video
参考 examples/GPT-6.3-Astra-running-dog.mp4 改进 vanishing-dog v3。目标是向右奔跑的狗，暂停时只见杂色。保持 1920×1080、60 帧/秒、15 秒、无声 MP4 和每轮 168.8 帧。沿用 v2 的自然伸肘和尾链，躯干用一套局部坐标，团身时只改变可见范围。按狗的右侧视角，从前到后为右侧前后腿、头颈、躯干、左侧前后腿。保留当前胸腹轮廓。接地时趾端每帧向左移动 12.8 像素，脚掌绕趾端滚动，腹下收腿时错开腕部和爪尖。先给出骨骼分镜和分层对照图，确认前不要绑定纹理或渲染视频。确认后再调整笔触端部、颜色混合和脚爪辨识度，背景每帧左移 12 像素，保留历史版本。
```

**v3 分镜确认后的追加要求**

```text
按已确认的右侧分层骨骼分镜制作第 3 版奔跑的狗的视错觉视频。保持规格、时长和奔跑速度不变。重点改善脚爪着地和腹下收腿时的辨识度，以及杂色纹理的质感，尽量跟原版保持一致。完成后与原版和第 2 版做同步对照，保留所有历史版本的资源和脚本。
```

**v3 循环修订**

```text
沿用已确认的 v3 动作、配色和种子 77，保留原成片。新文件仍为 1920×1080、60 fps、15 秒无声 MP4。每轮改为 180 帧，步频降低约 6.22%，背景同步减速，整片循环 5 轮。验证跨接缝的相邻帧。
```

### v4

```text
$optical-illusion-video
参考 examples/GPT-6.3-Astra-running-dog.mp4 制作 vanishing-dog v4。向右奔跑的狗播放时显形，暂停后融入深底彩色笔触。16:9、1920×1080、60 帧/秒、15 秒、无声 H.264 MP4。沿用已确认的 180 帧一轮，5 轮无缝循环。使用程序化骨骼和固定种子 77。保留自然伸肘、尾链、单块躯干、右腿在前、头颈在躯干前、左腿在后。锁定支撑趾和脚掌滚动，腹下错开腕部和爪尖。先交付骨骼分镜和分层对照，等我确认，再绑定纹理和渲染。届时重点改善承重脚爪的运动边界和笔触质感，按同相位对照原片和 v3，验证暂停隐形及循环接缝。保留历史版本的资源和脚本。
```

**v4 分镜审核期间的补充要求**　参考原片平滑的外轮廓和身体内部遮挡。先检查完整笔触越界，再用各层独立纹理与平滑覆盖遮罩处理，避免前后腿、头颈和躯干互相串色。暂停时不能露出描边。

**v4 分镜确认后的追加要求**

```text
按确认的骨骼分镜与新贴图边缘处理方案制作第 4 版奔跑的狗。重点处理各部位的外轮廓和内部重叠部分，尽量贴近原片。规格、时长、奔跑速度保持与 v3 循环版一致。交付后对比原片与 v3 循环版，保留历史脚本和资源。
```

已完成 [v4 正片、验证与三片对照](source/v4/README.md)。成片为本地 `vanishing-dog-v4.mp4`，原速对照为 `analysis/v4/comparison.mp4`，边缘细节为 `analysis/v4/vanishing-dog-v4-edges.png`。

### v5

```text
$optical-illusion-video
参考 examples/GPT-6.3-Astra-running-dog.mp4 和 vanishing-dog v4。直接制作第 5 版奔跑的狗，复用已确认的 v4 骨架、遮挡和步频，向右奔跑，播放显形、暂停融入杂纹。16:9、1920×1080、60 fps、15 秒、无声 H.264 MP4，每轮 180 帧，共 5 轮无缝循环。用种子 77 程序绘制深底蓝红金短笔触。改善笔触质感、承重脚爪辨识度与暂停隐形，保持自然伸肘和尾链。对比原片与 v4，保留所有历史资源和脚本。
```

[重建 v5 和对照视频](source/v5/README.md)。本地文件为 `vanishing-dog-v5.mp4`、`analysis/v5/comparison.mp4` 和 `analysis/v5/loop-join.mp4`。步态不变，独立背景每帧左移 10 像素。

## 从源码复现

**v3 循环版**请按 [循环修订与接缝验证](source/v3/README.md) 使用 `--loop` 生成 `vanishing-dog-v3-loop.mp4`。下方命令保留历史版的原始速度。

在仓库根目录使用 PowerShell。选择 v1、v2 或 v3，已有同名文件只做验证。v1 的 CRF 为 15，v2、v3 为 16。后两版每轮按小数帧采样，15 秒内约 5.33 轮。保留 `source/v2/swing.npz` 和 `source/v3/swing.npz`，重放无需重新拟合。

```powershell
$rev = 'v3'
$d = 'output/vanishing-dog'
$s = 'skills/optical-illusion-video/scripts'
$py = (python -B "$s/preflight.py" | ConvertFrom-Json).python
if ($rev -notin 'v1','v2','v3') { throw '请选择 v1 到 v3' }
$movie = "$d/vanishing-dog-$rev.mp4"
if (!(Test-Path -LiteralPath $movie)) {
    & $py -B "$d/source/$rev/encode.py" $movie --seed 77
    if ($LASTEXITCODE) { throw '编码失败' }
}
& $py -B "$s/verify.py" $movie --size 1920x1080 --fps 60 --seconds 15
```

v3 分镜修订稿已确认并用于渲染。成片位于本地 `output/vanishing-dog/vanishing-dog-v3.mp4`，三版原速对照位于 `analysis/v3/comparison.mp4`。[测量结果与对照复现命令](source/v3/README.md)

### 只重建 v3 分镜

以下命令会从原片生成本地运动缓存，重建分镜与分层图并检查 900 帧。会读取 v2 的骨架参数，无需 v2 视频。重建会写入同名分镜文件，有本地修改时请先备份。

```powershell
$py = (python -B skills/optical-illusion-video/scripts/preflight.py | ConvertFrom-Json).python
$src = 'output/vanishing-dog/source/v3'
& $py -B "$src/reference.py"
& $py -B "$src/storyboard.py"
& $py -B "$src/details.py"
```

**审核记录**　初稿把躯干盖在两侧腿上。修订稿按右侧近、左侧远重排，保留整体躯干和全部关节轨迹。查看 [分层图](analysis/v3/layers.png) 中 F028、F070 和 F084 的肩、髋和腹下交叉。近侧腿为绿色，远侧腿为橙色。
