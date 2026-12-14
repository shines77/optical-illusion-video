---
name: optical-illusion-videos
description: >-
  Analyze and create motion-defined optical illusion videos where a moving subject appears during playback and disappears into matching texture when paused. Includes a reproducible galloping horse example and encoded-video checks.
  分析和制作“播放显形、暂停消失”的运动视错觉视频，适用于彩条或粒子纹理中的隐形主体、奔马动画复现与成片检查。
metadata:
  version: "v1.0.0"
  author: "shines77(gz_shines@msn.com)"
  github: "https://github.com/shines77/optical-illusion-videos"
---

# 运动显形视错觉视频

让观看者凭一组纹理的共同运动看见主体。单独取出任何一帧，主体和背景都应有相近的颜色、密度、方向分布和清晰度。视频本身无需检测播放器是否暂停。

## 分析样片

准备带 NumPy、OpenCV 的 Python 环境，以及支持 libx264 的 FFmpeg 和 ffprobe。以下命令从仓库根目录执行，独立安装时将脚本目录换成此技能的实际路径。缺少 Python 依赖时可在项目虚拟环境中运行 `python -m pip install numpy opencv-python-headless`。

```powershell
$s = "skills/optical-illusion-videos/scripts"
$ref = (Get-ChildItem -LiteralPath samples -Filter "*.mp4" | Select-Object -First 1).FullName
python -B "$s/analyze.py" "$ref" --frame 180 --diagnostic output/vanishing-gallop/analysis/reference-motion.png
```

多份样片时明确指定目标路径。选择几个有后续帧的位置，对比原始静帧和运动差分图。脚本在上下边带寻找平移量，对齐背景后取灰度绝对差。原始狗样片在第 180、412 帧附近每帧向左平移约 9 像素，差分中狗的身体与四肢显现。遇到边带被遮挡、背景旋转或匹配分数低时，另选背景块或改用局部光流。差分图只用于诊断。

## 对齐奔跑节奏

背景速度和动物步频要分开测量。将连续帧按背景位移对齐后取绝对差，缩小并平滑差分图，在腿部区域减去时间均值，比较不同帧间隔下的归一化相关性。按前后腿伸展、着地、收拢的顺序确认完整周期，避免把左右腿交替误判成一轮。若帧率不同，按秒换算周期。

狗样片的前后两段均在间隔 169 帧时出现完整步态复现，60 fps 下约 2.82 秒。第一版奔马的 48 帧周期使腿部摆速过快。要匹配样片，使用 `--stride 169 --cycles 5`，保持背景每帧移动 10 像素，重新插值姿态。另查落地阶段彩条是否与背景同向同速，必要时缩小腿部纹理的水平位移，保持马蹄轨迹连续。

## 复现奔马

```powershell
$out = "output/vanishing-gallop/vanishing-gallop-v1.mp4"
python -B "$s/render.py" "$out" --seed 77 --stride 48 --cycles 18 --crf 16
python -B "$s/check.py" "$out" --stride 48 --cycles 18
ffprobe -v error -show_entries stream=codec_name,width,height,pix_fmt,avg_frame_rate,nb_frames,duration "$out"
```

渲染器需要未占用的输出路径。默认输出 1920×1080、60 fps、H.264、yuv420p 的无声 MP4。时长等于步幅帧数乘以周期数再除以帧率，示例共 864 帧、14.4 秒。改变 `--stride` 调整步频，改变 `--cycles` 调整周期数，检查时传入相同参数。当前背景每帧左移 10 像素，纹理周期宽度等于总帧数乘以 10，至少需要 196 帧以覆盖画面和边距。

将两个版本的成片、分析图和渲染源码快照放在 `output/vanishing-gallop/`。第二版还调整了小腿宽度、后蹄轨迹和纹理位移。已有本地快照时，用下列命令复现，避免用第一版脚本只改步频来替代第二版。

```powershell
$root = "output/vanishing-gallop"
$out = "$root/vanishing-gallop-v2-replay.mp4"
python -B "$root/source/v2/render.py" "$out" --stride 169 --cycles 5
python -B "$root/source/v2/check.py" "$out" --stride 169 --cycles 5
```

## 迁移到其他主体

1. 先检查一个动作周期的剪影，确保特征部位清楚、关节相连、接地位置稳定。奔马示例在 [horse.py](scripts/horse.py) 中用 16 组关键姿态做周期插值，左右腿错相，鬃尾延迟摆动。渲染一轮时取相位区间 `[0, 1)`，避免重复末帧。
2. 在工作副本中替换 `gallop(phase)`。返回二维 uint8 区域图与各区域的位移。0 是背景，1 是躯干，2 到 5 是四肢。躯干使用水平位移和逐列竖直位移，四肢使用二维跟踪中心。更换部位数或画幅时同步修改 [render.py](scripts/render.py) 中的粒子场数量、覆盖范围与位置计算。若用外部剪影，只取形状和动作，不把其原色混入画面。
3. 各区域使用同一套彩条参数，给每个区域独立生成可连续跟踪的粒子。按中心点决定整根彩条是否出现，按相同颜色顺序跨区域绘制，最后统一柔化。逐帧重随机会破坏运动连续性，沿轮廓裁断彩条会泄露边界。
4. 播放时轮廓弱，先调大主体和背景的相对位移，检查肢体纹理是否跟随关节。暂停仍露形，检查区域间色差、遮罩切口、压缩模糊和粒子覆盖缺口。对最终转码文件重复检查。

## 验收

- 用 [analyze.py](scripts/analyze.py) 检查多组相邻帧。原帧应只有杂乱纹理，对齐背景后应能恢复运动主体。检查首尾衔接，避免全屏跳动。
- [check.py](scripts/check.py) 专用于随附的奔马渲染器。它逐帧解码，在半分辨率下补偿背景位移，比较马内外灰度变化、亮度、对比度和细节，并计算差分区域与目标剪影的交并比（IoU）。默认样例的运动变化均值约为 47 和 1.6，亮度差约 0.63，平均 IoU 约 0.85。数值用于同配置回归，不是通用感知阈值。改主体或速度时同时调整参考遮罩、补偿量和阈值。
- 按目标帧率播放并随机暂停，检查细肢、头部和尾部。若仅完成数值和抽帧检查，说明验证范围。交付时提供成片路径、时长、规格和简明原理。
