# 奔跑的狗 v3 · 整体躯干与承重脚掌

## 15 秒循环修订版

已确认保留 15 秒、60 fps，改为 5 轮，每轮 180 帧。新文件为 `vanishing-dog-v3-loop.mp4`，原始非循环版及下方的历史对照全部保留。先在仓库根目录运行以下命令。

```powershell
$s = "skills/optical-illusion-video/scripts"
$py = (python -B "$s/preflight.py" | ConvertFrom-Json).python
$d = "output/vanishing-dog"
$m = "$d/vanishing-dog-v3-loop.mp4"
if (!(Test-Path -LiteralPath $m)) { & $py -B "$d/source/v3/encode.py" $m --loop }
& $py -B "$s/verify.py" $m --size 1920x1080 --fps 60 --seconds 15
& $py -B "$d/source/v3/loop.py" $m --frames 900
```

步频下降约 6.22%。保持原轨迹，接地脚爪从每帧左移 12.8 像素变为 12.004 像素，背景同步从 12 降至 11.2533 像素。原随机场裁出 10128 像素的周期条带，保留首屏及骨段笔触。第 900 帧只在内存中验证，与第 0 帧渲染结果逐像素相同。实际仅编码 0–899 帧。

完整解码后，帧 899 到帧 0 的灰度绝对差均值为 36.60，片内四次同相位跨步为 37.19–37.57。压缩会带来像素差。可在本地 `analysis/v3/loop-join.mp4` 中查看接缝，第一秒为片尾，第二秒为片头。

## 原始版本

[12 格分镜](../../analysis/v3/rig-board.png) · [原片、v2、v3 躯干和足端分层](../../analysis/v3/layers.png) · 同相位完整剪影（本地 `reference-comparison.png`）

[作品提示词及编码命令](../../README.md) · 本地成片 `output/vanishing-dog/vanishing-dog-v3.mp4`，1920×1080、60 fps、15 秒、900 帧、无声 H.264 MP4。每轮 168.8 帧，原速截取约 5.33 轮，整片不做首尾无缝循环。右侧分层分镜已确认。成片使用同一个姿态函数，未改变关节轨迹。

分镜审核时只修正遮挡。与 `6a77d34` 中的上一稿逐帧比较，900 帧的关节位置和外轮廓全部相同。分镜上的关节连线会穿过被遮挡部位，实际可见范围以分层图的色块为准。其余对照图和 JSON 可用下方命令在 `analysis/v3/` 本地生成。

## 动作修改

- `dog.py` 保留 v2 的躯干运动基准、前腿展开时的肘腕角度、尾链以及接地时序。`swing.npz` 是从 v2 复制的固定动作参数，加载骨架时必需。
- 躯干只用一套局部坐标，脊背、胸腹与骨盆作为连续轮廓。沿原片 16 个相位估算背线，团身时收窄可见区域。按狗的右侧视角，前后腿均让右腿覆盖头颈和躯干，头颈覆盖躯干，左腿在躯干之后。颈根保持上一稿的高度和宽度。原片可提供运动轮廓参考，其内部分层为推测。
- 脚爪以趾端接地点为支点，着地后放下掌部、蹬离前提起。每只脚接地时相对画面仍向左移动 12.8 像素/帧。收腿时两侧腕部高低错开，后爪与远侧前腕错开。
- 900 帧检查（本地 `rig-check.json`） 验证四肢定长、接地位置、单一连通轮廓、边界与周期。分镜白线为躯干和头尾，绿色为近侧，橙色为远侧，足底短横线为接地标记。分层图中蓝色表示躯干，紫色表示颈部和头部。
- 局部指标（本地 `details.json`） 在 F056–F101 逐帧计算四只爪尖任意两点的最小投影距离。v2 最小 50.67 像素，v3 最小 79.09 像素。参考网格中以肩点为右上角取向后、向下各 25 个单位的方形，与原片差分估计比较，超出比例为 4.26% → 1.59%，未覆盖比例为 3.04% → 5.14%。胸腹有意收窄，须目视判断幅度。
- 169 相位剪影交并比（本地 `pose-comparison.json`） 全身 0.7949 → 0.7975，下肢区域 0.6221 → 0.6075。脚爪错开偏离部分原片投影，成片运动强度另见下表。原片中与背景同速的物体可能在差分图中缺失。

## 纹理与渲染

沿用 v2 的 12 像素/帧背景位移、种子 77 和 CRF 16。`render.py` 在 31 个部件各自的局部坐标中一次生成笔触。躯干共用一组笔触，折叠时按中心归属显示或遮挡。接地时在脚掌局部坐标内叠加小幅滚动。设承重阶段进度为 u，附加转角为 `0.26 × sin(2πu) × sin(πu)` 弧度，峰值约 11.5°，在落地、离地时归零。趾端轨迹和剪影保持不变。

前景与背景共享暗边、偏心高光、分层混色和色度柔化。用 169 帧试片比较初版笔触与最终方案。`--profile study` 同时关闭掌面附加滚动并恢复试片配色，不能单独归因于某一项调整。

## 解码对比

在 `analysis/v3/` 内查看本地结果。`comparison.mp4` 的上排从左到右为原片、v2、v3，下排为抵消背景平移后的相邻帧灰度绝对差。以各片首幅画面对齐，截取共同的 844 帧，60 fps，约 14.07 秒。原片按 1206×776 裁切，v2、v3 取中间 1680×1080，缩至相同大小。下排最后一帧沿用上一对差分。仅对照视频做了裁切。

| 量 | 原片 | v2 | v3 |
| --- | ---: | ---: | ---: |
| 步态周期（帧） | 168.8 | 168.8 | 168.8 |
| 等比例背景速度（像素/帧） | 12.54 | 12 | 12 |
| 纹理自相关半宽（同尺度像素） | 5.73 | 5.68 | 5.78 |
| 灰度均值 | 53.39 | 52.88 | 54.19 |
| 灰度中位数 | 45.41 | 42.90 | 44.70 |
| 灰度标准差 | 41.72 | 43.20 | 43.54 |
| 接地脚掌差分中位数（119 个样本） | — | 4.14 | 8.26 |
| 收腿阶段离地脚掌差分中位数（176 个样本） | — | 43.10 | 46.33 |

- 步频根据连续运动轮廓的重复间隔估计。纹理每 30 帧抽样，原片空间尺度乘以 1680/1206。`texture-comparison.png` 中 v3 的笔触有更多混色，中间色调接近原片，边缘仍偏柔，最暗处更深。
- `paws.py` 在第一轮内取各自脚掌可见区域的平均绝对差，再求样本中位数。收腿统计使用 F056–F101，接地时排除初触瞬间。原片没有精确脚掌标签，故只做图像对照。`vanishing-dog-v3-paws.png` 显示落爪与收腿比 v2 更分明，F084 附近几条腿仍会重叠，F112 附近后爪仍比原片淡。这个指标表示相对运动强度，不能换算为人眼识别率。
- `check.py` 抽查暂停和运动画面，并在半分辨率上对 899 对相邻帧测量。模型内外平均灰度绝对差均值为 0.483（0–255），差分区域与模型剪影的平均交并比为 0.845。第一轮下肢第 3 骨段间隔 0.2 秒的局部相关系数中位数为 0.998。`diagnostic.jpg` 左列为暂停帧，右列为运动信号。

## 重建试片与对照

先按[作品 README](../../README.md) 在仓库根目录重建 v2 与 v3 正片。原片取自 `examples/GPT-6.3-Astra-running-dog.mp4`。播放器对比及脚爪统计均需保留 v2 的视频和源码。编码器与对照视频脚本拒绝覆盖同名视频。

```powershell
$d = "output/vanishing-dog"
$src = "$d/source/v3"
$a = "$d/analysis/v3"
$s = "skills/optical-illusion-video/scripts"
$py = (python -B "$s/preflight.py" | ConvertFrom-Json).python
$m = "$d/vanishing-dog-v3.mp4"
if (!(Test-Path "$a/trial-brush.mp4")) { & $py -B "$src/encode.py" "$a/trial-brush.mp4" --frames 169 --profile study }
if (!(Test-Path "$a/trial-roll.mp4")) { & $py -B "$src/encode.py" "$a/trial-roll.mp4" --frames 169 }
& $py -B "$src/check.py" $m
& $py -B "$src/paws.py" $m
& $py -B "$s/profile_texture.py" "examples/GPT-6.3-Astra-running-dog.mp4" "$d/vanishing-dog-v2.mp4" $m --every 30
if (!(Test-Path "$a/comparison.mp4")) { & $py -B "$src/compare.py" }
& $py -B "$s/verify.py" "$a/comparison.mp4" --size 1920x952 --fps 60 --seconds 844/60
```

给 `check.py` 加上 `--diagnostic "$a/diagnostic.jpg"` 可写出暂停与运动对照，目标文件需尚不存在。给 `paws.py` 传入试片路径即可评估试片。

## 重建分镜

在仓库根目录运行。对照需要保留 v2 的 `dog.py` 及 `swing.npz`，首次执行 `reference.py` 可从仓库原片重建差分缓存。当前缓存为 v2 同名文件的副本。

```powershell
$src = "output/vanishing-dog/source/v3"
$py = (python -B skills/optical-illusion-video/scripts/preflight.py | ConvertFrom-Json).python
& $py -B "$src/reference.py"
& $py -B "$src/storyboard.py"
& $py -B "$src/details.py"
```
