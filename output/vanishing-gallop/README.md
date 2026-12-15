# 消失的奔马

[作品索引](../README.md) · [原始参考片](../../examples/GPT-6.3-Astra-running-dog.mp4) · [中文技能](../../skills/optical-illusion-video/SKILL.md)

马向右奔跑，播放时观众依靠笔触的相对运动看见马，暂停时只剩杂色。v1 至 v5 已完成，使用 16:9、1920×1080、60 fps、无声 H.264 MP4。所有图形由程序生成，种子为 77。早期要求如需图片使用 ChatGPT ImageGen，实际没有调用生图服务。

| 源码 | 每轮帧数 × 轮数 | 时长 | 主要变化 |
| --- | --- | --- | --- |
| [v1](source/v1/) | 48 × 18 | 14.4 秒 | 按躯干和四肢分区移动笔触 |
| [v2](source/v2/) | 169 × 5 | 845/60 秒 | 降低步频，让腿部动作更易追踪 |
| [v3](source/v3/reproduce.md) | 180 × 5 | 15 秒 | [骨段局部纹理](analysis/v3/rig-board.png)，深色背景 |
| [v4](source/v4/reproduce.md) | 180 × 5 | 15 秒 | [定长骨骼分镜](analysis/v4/rig-board.png)，落蹄约束和鬃尾跟随 |
| [v5](source/v5/README.md) | 180 × 5 | 15 秒 | [侧面分层](analysis/v5/layers.png) · [分镜](analysis/v5/rig-board.png)，近侧腿覆盖躯干、摆动期错开四蹄，分层裁切斜笔触 |

## 调用技能的提示词

以下按历史要求和实际参数整理，包含当时未明确给出、由制作时确定的数值。可单独复制一段在新工作区使用。已有同名版本时，复现请使用下方脚本，创作变体请另选标题或新版本。

### v1

```text
$optical-illusion-video
参考 examples/GPT-6.3-Astra-running-dog.mp4，分析为什么运动时能看见狗、暂停就消失。制作 vanishing-gallop v1，让一匹侧面的马向右奔跑，暂停后只见深底蓝、红、金色杂色。躯干和四条腿分别带动笔触，背景每帧左移 10 像素。1920×1080、60 帧/秒、无声 MP4，48 帧一轮，共 18 轮，时长 14.4 秒。优先程序化绘制，如需图片使用 ChatGPT ImageGen。保存源码和参数。
```

### v2

```text
$optical-illusion-video
制作 vanishing-gallop v2。参考 examples/GPT-6.3-Astra-running-dog.mp4 的奔跑速度，解决马腿移动太快、四肢难辨的问题。保留深底蓝红金短笔触、背景每帧左移 10 像素和暂停消失效果。让马向右跑，169 帧一轮，5 轮共 845 帧。输出 1920×1080、60 帧/秒的无声 MP4。统一存放在 output/vanishing-gallop/，保留 v1。
```

### v3

```text
$optical-illusion-video
参考 examples/GPT-6.3-Astra-running-dog.mp4 制作 vanishing-gallop v3。让侧面奔马的躯干、头颈、四肢、鬃尾分段运动，笔触固定在骨段局部坐标，运动时保持稳定，暂停看不到轮廓。深色杂色背景每帧向左 14 像素。用随机种子 77，180 帧一轮，5 轮无缝循环。1920×1080、60 帧/秒、15 秒、无声 MP4。保留历史版本。
```

### v4

```text
$optical-illusion-video
一句话要求：帮我制作一个宽高比 16:9，1080p，60帧/秒，时长15秒的 Mp4 视频，动画效果是一匹奔跑中的马。
制作 vanishing-gallop v4，参考 examples/GPT-6.3-Astra-running-dog.mp4 的暂停消失效果。先用真实姿态函数画骨骼分镜，确认后再绑定纹理。四肢定长，用逆运动学约束落蹄，区分遮挡，鬃尾有相位滞后。深底蓝红金笔触随各自骨段移动，背景每帧向左 14 像素，种子 77。无声，180 帧一轮、5 轮循环。保留所有历史源码与资源。
```

### v5

```text
$optical-illusion-video
制作 vanishing-gallop v5。参考 examples/GPT-6.3-Astra-running-dog.mp4 和奔狗 v2 至 v5 的制作经验，沿用奔马 v4 的定长骨架、鬃尾运动、接地时序与 180 帧步态。让近侧腿盖住肩髋，远侧腿在躯干后面，交叉时错开蹄端。先做分镜、分层对照和接地分析，等我确认后再绑定纹理或制作任何视频。计划为 1920×1080、60 fps、15 秒、5 轮无缝循环的无声 H.264 MP4。程序生成深底蓝红金杂纹，种子 77。分层处理贴图边缘，分别检查承重、收腿、暂停及首尾接缝，保留历史资源和脚本。
```

分镜确认后续用同一版号。

```text
按已确认的分镜和纹理方案制作奔马 v5，沿用 v4 的视频规格、时长与奔跑速度。给 38 个部件绑定斜切短笔触，用子像素覆盖率分别处理外轮廓与内层遮挡。承重期检查蹄端相对背景的纹理变化，固定每个蹄端的采样位置。完成后同步对比 v4，保留所有历史版本的资源与脚本。
```

[分镜重建、制作命令与实测对照](source/v5/README.md)包含正片、试片与循环检查。

## 从源码复现

在仓库根目录用 PowerShell 选择 `$rev`，各版本入口的默认值对应上表。v1、v2 的 CRF 为 16，v3 至 v5 为 15。已有同名文件时跳过编码，只做验证。

```powershell
$rev = 'v5'
$d = 'output/vanishing-gallop'
$s = 'skills/optical-illusion-video/scripts'
$py = (python -B "$s/preflight.py" | ConvertFrom-Json).python
$seconds = @{ v1 = '14.4'; v2 = '845/60'; v3 = '15'; v4 = '15'; v5 = '15' }
if (!$seconds.ContainsKey($rev)) { throw '请选择 v1 到 v5' }
$entry = if ($rev -in 'v1','v2') { 'render.py' } else { 'encode.py' }
$movie = "$d/vanishing-gallop-$rev.mp4"
if (!(Test-Path -LiteralPath $movie)) {
    & $py -B "$d/source/$rev/$entry" $movie --seed 77
    if ($LASTEXITCODE) { throw '编码失败' }
}
& $py -B "$s/verify.py" $movie --size 1920x1080 --fps 60 --seconds $seconds[$rev]
```

v3 的额外纹理跟踪对照需要本地 v2、v3 成片。v4 的分镜、骨长审计和运动检查见 [v4 复现说明](source/v4/reproduce.md)。
