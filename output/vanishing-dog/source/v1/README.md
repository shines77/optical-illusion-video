# 奔跑的狗 · v1

[成片](../../vanishing-dog-v1.mp4) · [原速并排对照](../../analysis/v1/side-by-side.mp4) · [相同步态阶段的运动轮廓](../../analysis/v1/motion-comparison.png) · [暂停帧](../../analysis/v1/pause.png)

目标是连续播放时看清向右奔跑的狗，暂停后只剩彩色笔触。程序直接绘制骨架和纹理，没有调用生图模型。分镜由用户确认后完成纹理绑定。

## 动作与纹理

- [原片](../../../../skills/optical-illusion-video/examples/running-dog.mp4) 为 1206×1106、60 fps。对齐每帧左移约 9 像素的背景，按约 168.75 帧一个周期累积差分，从 16 个姿态标记髋、肩、头和足端。差分只反映相对运动，无法确定原片内部使用的动画技术。
- [骨骼分镜](../../analysis/v1/rig-board.png) 每 15 帧一格，青绿和橙色分别代表近侧与远侧。周期曲线、固定长度四肢与接触约束决定姿势。[骨骼检查](../../analysis/v1/rig-check.json) 遍历 180 帧，记录了接触区间、角度和长度。
- 33 个部件各自绑定固定笔触。配色、密度和随机种子 77 沿用奔马 v4。支撑爪每帧向左 12 像素。试片用 12 和 14 两种背景速度对照，选用 14 保留接触时的相对运动。两组各 128 个支撑爪样本，补偿背景位移后，爪部平均灰度绝对差的中位数由 0.33 升至 13.20（0–255）。[试片对照图](../../analysis/v1/trial-paws.png) 上排 12，下排 14。
- 成片为 1920×1080、60 fps、15 秒、无声 H.264 MP4，每 180 帧一轮，共五轮。原速并排对照保留两个视频各自的播放速度，左为原版，右为 v1，截到较短的原片结束。对照图按动作相位选取六对相邻帧，补偿背景平移后取灰度绝对差，平滑并放大。为便于比较，轮廓图裁到了共同的动作范围。

## 观察结果

腾空与再伸展时，方向和躯干姿势接近参考。v1 一轮 3 秒，步频较参考低约 6.25%。原版笔触在画面中显得更粗，尾巴弯曲更明显。v1 的后腿在收拢时重叠较多，前爪支撑时的运动差分较弱。若继续迭代，可先调整腕部与跗关节收拢的相位差，再单独对比笔触尺度。

[全片指标](../../analysis/v1/metrics.txt) 使用半分辨率，在每对相邻帧中对齐背景后，对 15×15 平滑的差分图取阈值 16，与当前帧程序剪影比较。交并比均值为 0.879，循环接缝为 0.897。前景与背景平均灰度差的绝对值在全片平均为 0.664。四段小腿在各自局部坐标内间隔 0.2 秒的灰度相关系数中位数为 0.981。以上结果用于检查本片的运动显形与纹理稳定性，不能当作与原版的相似度或观众识别率。

[接缝分析](../../analysis/v1/comparison.json) 显示，未压缩的第 900 帧与第 0 帧完全一致。解码后，全分辨率首尾帧的背景补偿差均值为 10.54，四个片内步态接缝为 9.24 至 9.34。首尾有轻微的像素差异。

## 复现

在仓库根目录执行。依赖 Python 3.10+、NumPy、OpenCV 和带 libx264 的 FFmpeg、ffprobe。下面的重渲染示例写入未占用的诊断文件，避免覆盖成片。`reference.py` 和 `storyboard.py` 可重建参考分析与分镜。`compare.py` 读取现有 v1 和原版，重建对照图与统计，保留已生成的并排视频。

```powershell
$src = 'output/vanishing-dog/source/v1'
$dir = 'output/vanishing-dog/analysis/v1'
$movie = "$dir/reproduction.mp4"
$py = (python -B skills/optical-illusion-video/scripts/preflight.py | ConvertFrom-Json).python
& $py -B "$src/encode.py" $movie --seed 77 --cycles 5 --stride 180 --scroll 14 --crf 15
& $py -B skills/optical-illusion-video/scripts/verify.py $movie --size 1920x1080 --fps 60 --seconds 15
& $py -B "$src/check.py" $movie
```

使用 `--cycles 1 --scroll 12` 和 `--cycles 1 --scroll 14` 可复现实验中的 `trial.mp4` 与 `trial-14.mp4`。`compare_trials.py` 会对这两个已有试片重新计算落爪信号。
