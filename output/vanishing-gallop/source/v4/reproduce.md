# 消失的奔马 V4

本版沿用 V3 的配色、种子、帧率、步频和无声 H.264 输出。固定四肢 20 段长度，求解蹄底接地目标，分配关节处的纹理归属，调整鬃尾相位滞后。程序化渲染无需额外图片。

使用 Python 3.14、NumPy、OpenCV 和支持 libx264 的 FFmpeg。项目根目录运行以下命令复现。输出采用独立文件名，原版文件不被覆盖。

```powershell
$d = "output/vanishing-gallop"
$src = "$d/source/v4"
$a = "$d/analysis/v4"
python -B "$src/storyboard.py" "$a/replay-board.png"
python -B "$src/audit.py"
```

目视检查分镜与逐帧结果，通过后执行下列命令。

```powershell
python -B "$src/encode.py" "$a/replay.mp4" --seed 77 --cycles 5 --stride 180 --crf 15
python -B "$src/check.py" "$a/replay.mp4" --diagnostic "$a/replay-motion.jpg"
```

原成片为 `vanishing-gallop-v4.mp4`，骨骼与编码检查结果在 `analysis/v4/`，分镜以 `rig-board.png` 为准。`rig-test-01.png` 是前蹄离地修正前的试稿。
