# 消失的奔马 v3

1920×1080，60 fps，900 帧，15 秒。五个步态周期，每周期 180 帧。背景每帧向左平移 14 像素，使用 12600 像素的纹理周期。由程序生成全部动画，不依赖外部图像资源。

## 复现

本次使用 Python 3.14.3、NumPy 2.4.2、OpenCV 5.0.0 和 FFmpeg 9.0.1（libx264）。在项目根目录执行，重渲染文件使用独立名称。

```powershell
$d = "output/vanishing-gallop"
python -B "$d/source/v3/encode.py" "$d/analysis/v3/replay.mp4" --seed 77 --stride 180 --cycles 5 --crf 15
python -B skills/optical-illusion-videos/scripts/verify.py "$d/analysis/v3/replay.mp4" --size 1920x1080 --fps 60 --seconds 15
```

## 骨骼与检查

`horse.py` 为每条腿定义 5 个分段，躯干、颈部和头部各 1 段，马尾 8 段，鬃毛 7 段。每帧按关节和姿态计算刚性变换，`render.py` 在骨段局部坐标内保持彩条身份、方向和颜色，关节重叠处按可见区域决定遮挡。蹄部接地时逐步转平。

`python -B output/vanishing-gallop/source/v3/check.py` 检查已归档的 v3 成片，并与 v2 比较。该对比需要保留 v2 视频及其 horse.py。每版取首个完整周期，按骨段中心和方向提取四条小腿的内部区域，仅统计共同可见比例超过 70% 的样本。相关性衡量纹理跟随程度。完整解码记录和运动差分对照图位于 `analysis/v3/`。
