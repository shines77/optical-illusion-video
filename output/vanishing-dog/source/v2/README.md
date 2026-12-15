# 奔跑的狗 v2 · 运动显形

[成片](../../vanishing-dog-v2.mp4) · [原速并排对照](../../analysis/v2/side-by-side.mp4) · [动作差分](../../analysis/v2/motion-comparison.png) · [纹理对照](../../analysis/v2/texture-comparison.png) · [暂停与运动](../../analysis/v2/diagnostic.jpg)

沿用已确认的分镜和姿态函数。前景、背景用同一组随机笔触，暂停时尽量看不出轮廓，播放时靠相对位移让人看到奔跑的狗。成片为 16:9、1920×1080、60 fps、15 秒、900 帧、H.264、BT.709、yuv420p、无声 MP4。[规格检查](../../analysis/v2/verify.txt) 已通过。保留原片步频，因此整片首尾不做无缝循环。

[骨骼分镜](../../analysis/v2/rig-board.png) · [原片、v1 与 v2 同相位对比](../../analysis/v2/reference-comparison.png) · [姿态验收](../../analysis/v2/rig-check.json) · [确认稿及源文件归档](../../analysis/v2/approved-board.zip)

## 前腿伸展修订 · 保留肘腕弧度

[原片与两次分镜对照](../../analysis/v2/foreleg-comparison.png) · [关键帧肘角](../../analysis/v2/extension.json) · [上一稿分镜](../../analysis/v2/straight-reach.png) · [上一稿脚本与诊断归档](../../analysis/v2/straight-reach.zip) · [最初分镜](../../analysis/v2/before-extension.png) · [最初版本归档](../../analysis/v2/before-extension.zip)

以原片连续差分中可见的腕部高度和爪端走向为参照，保留两侧肩点滑动。根据前摆、腾空、下落和承重分别给定两腿的弯肘量、腕部回转、爪尖俯仰与末端偏移，使用连续插值过渡。以固定骨长从爪尖倒推肩点，落地后不移动既定接触目标。

F155 的近侧和远侧肘内角从上一稿 177.1°、177.0° 调整到 157.0°、162.9°，到 F000 展开到 164°、168°。这些角度来自模型，原片只能提供二维运动轮廓。调用 pose 时默认输出本稿，给定 natural=False 可对照上一稿，extend=False 可对照初版。后腿、躯干、尾链及步频保持不变。

## 原片与动作

- [周期测量](../../analysis/v2/timing.json) 在消除每帧左移 9 像素的背景后，计算相隔一到四个周期的轮廓相关峰值。实测 168.78–168.82 帧，取 168.8 帧。按 `(i / 168.8) % 1` 取样，不将周期取整。15 秒为约 5.33 轮，步态周期自身连续，整片首尾不处于同一姿态。若选择无缝循环，则需回到每轮 180 帧或改变时长。
- v2 使用 v1 的原片差分缓存副本。每轮 169 个运动轮廓，用于对齐比较。分镜帧号按实际采样时刻取整。参考轮廓是从视频估算的，原片没有提供骨骼数据。
- 16 个姿态引导脊柱、耳朵、尾根和尾尖。尾巴分成 10 段，按侧视投影弧长重采样。四肢每条 4 段，锁定长度，支撑期爪尖每帧向左 12.8 像素。`fit.py` 从 32 个相位估计腾空脚爪的平面位置、屈曲和脚掌转角修正，加入时序平滑和足间距约束。参数保存在 `swing.npz`，使用时必须与 `dog.py` 一起保留。
- [同相位剪影交并比](../../analysis/v2/pose-comparison.json) 对原片差分图高斯平滑后以 16 为阈值，归一到相同范围，计算 169 个相位的平均值。全身 0.6912 → 0.7949，画面下部（参考坐标 y ≥ 130）0.5539 → 0.6221，尾部区域（髋关节后方 22 个单位以外）0.3610 → 0.7759。该测量用于拟合检查，存在区域重叠，不能推断成片的主观可见度。

## 成片对照

[原始样片](../../../../examples/GPT-6.3-Astra-running-dog.mp4) 的画幅为 1206×1106。原速对照左为原片，右为 v2。分别取原片 y=148 起的 776 行和成片 x=120 起的 1680 列，等比例近似对齐主体，每侧显示为 840×540。两边以首幅画面为零点，保留共同的 844 帧，时长约 14.07 秒。只在并排版中裁切。

| 指标 | 原片 | v1 | v2 |
| --- | ---: | ---: | ---: |
| 一轮步态的帧数 | 168.8 | 180 | 168.8 |
| 背景每帧向左位移，折算至相同主体尺寸（像素） | 12.54 | 14 | 12 |
| 纹理自相关半宽，同尺度（像素） | 5.73 | 4.44 | 5.68 |
| 灰度均值 | 53.39 | 56.28 | 52.88 |
| 灰度标准差 | 41.72 | 39.87 | 43.20 |
| 灰度中位数 | 45.41 | 52.43 | 42.90 |

[原片与 v1 基线](../../analysis/v2/texture-baseline.json) 和 [成片测量](../../analysis/v2/final-texture.json) 每 30 帧取样一次。自相关半宽用于估计纹理尺度，原片按 1680 / 1206 折算。[实测周期](../../analysis/v2/comparison.json) 来自解码后抵消背景平移的帧差。原片和 v2 相隔一至四轮的周期估计均在 168.78–168.82 帧范围内。

- 腾空前伸（F155、F000）、尾巴抬起（F056）与参考片接近。F028 的前爪、F113 的后爪在接地时信号较弱，F084 收腿时腹下几条腿更容易重叠。v2 的笔触端部较圆、颜色分界较清楚，原片笔触之间有更多颜色混合。
- 两种背景速度使用相同的初始配色和骨架试渲染。[119 个接地样本](../../analysis/v2/speed-comparison.json) 的爪部差分中位数由 1.97 增至 4.69。选每帧 12 像素，较等比例原速慢 4.3%，支撑爪仍为 12.8 像素。此取舍保持步频和接触约束，减少爪部与背景同步移动的时间。
- [逐帧检查](../../analysis/v2/check.txt) 在半分辨率下对 899 对相邻帧消除背景平移，15×15 平滑后按阈值 16 提取活动区域，与当前模型剪影的平均交并比为 0.837。同一帧模型内外平均灰度的绝对差均值为 0.434（0–255）。在第一轮跟踪四肢第 3 段，剔除遮挡较多的局部采样，间隔 0.20 秒的局部纹理相关系数中位数为 0.990。这些是解码诊断，不等同于人眼识别率。

## 纹理与编码

`render.py` 为背景和 36 个骨段分别建立固定笔触，种子为 77。笔触中心、方向和颜色在局部坐标中固定。每帧根据骨架旋转平移，按中心归属决定遮挡，并分层绘制暗底、彩色笔身与偏向一端的高光。前景与背景共享相同的绘制与模糊步骤。`encode.py` 按帧号依次送入 FFmpeg，以 libx264、CRF 16 和 faststart 封装。

## 重建诊断

在仓库根目录运行。分析和分镜直接取自参考片与姿态函数，无需额外图片资源。用下列命令重建本版分析，`compare_poses.py` 会只读载入 v1 的姿态函数。

```powershell
$src = "output/vanishing-dog/source/v2"
$skill = "skills/optical-illusion-video"
$py = (python -B "$skill/scripts/preflight.py" | ConvertFrom-Json).python
& $py -B "$src/timing.py"
& $py -B "$src/reference.py"
& $py -B "$src/fit.py"
& $py -B "$src/storyboard.py"
& $py -B "$src/extension.py"
& $py -B "$skill/scripts/profile_texture.py" "examples/GPT-6.3-Astra-running-dog.mp4" "output/vanishing-dog/vanishing-dog-v1.mp4" --every 30
```

## 复现渲染与验收

直接渲染可跳过姿态拟合，沿用已确认的 `dog.py` 和 `swing.npz`。在仓库根目录运行，编码器拒绝覆盖现有目标。复验时直接用现有成片并跳过编码命令。`compare.py` 重建诊断图片与统计，已有并排视频会保留。

```powershell
$src = "output/vanishing-dog/source/v2"
$out = "output/vanishing-dog/analysis/v2"
$movie = "output/vanishing-dog/vanishing-dog-v2.mp4"
$s = "skills/optical-illusion-video/scripts"
$py = (python -B "$s/preflight.py" | ConvertFrom-Json).python
if (!(Test-Path -LiteralPath $movie)) { & $py -B "$src/encode.py" $movie }
& $py -B "$s/verify.py" $movie --size 1920x1080 --fps 60 --seconds 15
& $py -B "$s/profile_texture.py" $movie --every 30
& $py -B "$src/check.py" $movie
& $py -B "$src/compare.py"
```

历史试片均为 169 帧，下列命令在目标文件尚未生成时使用。`--flat` 和 `--shaded` 分别载入 `render_flat.py` 和 `render_shaded.py`，最终试片与成片均载入 `render.py`。

```powershell
& $py -B "$src/encode.py" "$out/trial-reference.mp4" --frames 169 --scroll 12.53731343283582 --flat
& $py -B "$src/encode.py" "$out/trial-12.mp4" --frames 169 --scroll 12 --flat
& $py -B "$src/speed_test.py"
& $py -B "$src/encode.py" "$out/trial-shaded.mp4" --frames 169 --scroll 12 --shaded
& $py -B "$src/encode.py" "$out/trial-matched.mp4" --frames 169 --scroll 12
```
