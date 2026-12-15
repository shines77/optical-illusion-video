# 奔跑的狗 v4 · 独立贴图与平滑遮挡

[12 格分镜](../../analysis/v4/rig-board.png) · [原片运动估计、v3 与 v4 分层](../../analysis/v4/layers.png) · [提示词与历史](../../README.md)

沿用 [v3 循环修订](../v3/README.md) 的 1920×1080、60 fps、15 秒、5 × 180 帧。参考姿态按动作相位对齐，原片的每轮时长约为 2.81 秒。`swing.npz` 来自 v3，存储摆腿轨迹。保持前伸时的肘腕弧度、尾链、整体躯干和近侧腿、头颈、躯干、远侧腿的前后关系。仅在收腿时微调关节弯曲和足端高度，收窄腕部轮廓。

## 如何检查

- 看 F030 承重和 F121 推离。脚掌绕趾端滚动，接地趾每帧向左移动 12.004 像素，与 v3 循环版相同。900 帧骨长、支撑轨迹、分层、连通性和姿态循环检查通过。
- 看 F075、F090、F102 的腹下交叉。F060–108 每帧取四爪中最近一对的平面距离，中位数从 99.71 增到 106.09 像素，最小值从 79.06 增到 82.41 像素。代价是与原片运动估计的下肢区域交并比从 0.608 降到 0.594。原片差分会遗漏同速区域，这个数值不代表主观清晰度。

## 在仓库根目录重建正片

分镜已确认。运行 [encode.py](encode.py) 默认生成 1920×1080、60 fps、900 帧的无声 H.264 MP4，BT.709、yuv420p、CRF 16，种子 77。仅依赖本版源码及 `swing.npz`，无需旧版成片。编码时在目标目录暂存一轮前景，预留约 2 GB 磁盘空间。已存在的成片不会被覆盖。

```powershell
$s = 'skills/optical-illusion-video/scripts'
$py = (python -B "$s/preflight.py" | ConvertFrom-Json).python
$d = 'output/vanishing-dog'
$a = "$d/analysis/v4"
$src = "$d/source/v4"
$m = "$d/vanishing-dog-v4.mp4"
New-Item -ItemType Directory -Force -Path $a | Out-Null
if (!(Test-Path -LiteralPath $m)) { & $py -B "$src/encode.py" $m }
& $py -B "$s/verify.py" $m --size 1920x1080 --fps 60 --seconds 15
& $py -B "$src/check.py" $m --json "$a/check.json" --diagnostic "$a/diagnostic.jpg"
```

[render.py](render.py) 在 31 个部件的局部坐标里分别绘制笔触，按姿态逆映射采样。背景的 10128 像素条带循环一次，每帧左移 11.2533 像素。前景重复五轮，背景连续移动。重复渲染虚拟第 900 帧与首帧相同，只编码 0–899。解码后末帧到首帧的平均灰度变化 36.38，片内同相位 36.81–37.21。首尾实际接缝见本地 `analysis/v4/loop-join.mp4`。900 帧前景与背景平均灰度差的绝对值均值为 0.47。下肢骨段相隔 12 帧的局部相关系数中位数 0.998。抽帧和差分不能替代观看者的实际感受。

## 分镜、纯色检查和历史诊断

```powershell
$py = (python -B skills/optical-illusion-video/scripts/preflight.py | ConvertFrom-Json).python
$src = 'output/vanishing-dog/source/v4'
& $py -B "$src/storyboard.py"
& $py -B "$src/test_coverage.py"
& $py -B "$src/reference.py"
& $py -B "$src/details.py"
& $py -B "$src/compare_poses.py"
# 需要本地已有 vanishing-dog-v3-loop.mp4
& $py -B "$src/edge_audit.py"
# 原速对照需要本地已有 vanishing-dog-v3.mp4
& $py -B "$src/inspect_edges.py"
```

单独执行 `storyboard.py` 只需要本目录中的 `dog.py` 和 `swing.npz`，可用 `--out` 指向空目录。其他命令按顺序读取仓库原片与 v3 源码，结果写入 `analysis/v4/`，同名诊断会更新。

## 着地偏淡的依据与后续试验

`edge_audit.py` 解码 v3 循环版首轮，补偿背景位移后，在可见脚爪边界内外各约 15 像素取相邻帧灰度绝对差。逐样本求内减外，再取中位数。承重为 4.33（86 个样本），收腿为 17.90（186 个），腾空摆动为 21.18（156 个）。承重时脚爪与背景每帧只相差约 0.75 像素。单独测脚爪内部变化会高估轮廓的辨识度。

## 外轮廓和内部遮挡的毛刺

运行 `inspect_edges.py` 在 `analysis/v4/` 重建 `edge-comparison.png` 和 `stroke-crossings.json`。用 v3 原速版作对照，避免调速干扰。上排将 F001 和 F002 按背景位移对齐后取灰度绝对差。下排跟踪背部特征点，把前后各三帧对齐到 F030 的躯干，再取差分中位数。左列原片、右列 v3。原片后腿和躯干分界能看到圆弧，v3 则有整笔越界。运动差分只能估计分界，不能证明原作者用了哪种遮罩或纹理。

v3 的 `Field.project` 只检查笔触中心，`Scene.render` 把各层笔触合并后按颜色绘制。即使 ID 图分层正确，笔触末端仍可越过轮廓。按种子 77 重算原速前 169 帧，共 315623 次前景笔触投影。其中 32301 次端点进入背景，46208 次进入其他部件，去重后 76115 次（24.1%）。统计使用两端中心线位置，未计笔宽、后续覆盖和压缩，不能解读为可见毛刺占比。

**v4 贴图边缘合成**　`pose(phase, mask_scale=4)` 只将可见性图的宽高放大四倍，关节与纹理坐标不变。[coverage_mask.py](coverage_mask.py) 的 `composite` 按每像素 16 个采样点的最终可见层混合颜色。各层传入铺满的独立图块，笔触和滤镜要留出边外余量。避免按中心删掉越界笔触，避免把不同部位的笔触合在一起按颜色重排。只在多个部位共用的像素做抗锯齿，部位内部保留原细节。

[纯色测试](test_coverage.py) 对照逐个采样点着色的结果，检查三层交汇和 7 个姿态的内外边缘，核对关节位置。只做子像素抗锯齿的试片暂停后接缝明显。正片对覆盖权重使用 σ=2 像素、半径 6 像素的高斯核，独立的纹理图仍保留原细节。首轮每五帧抽样，跨内部边界的相邻像素灰度差从试片的 22.94 降为 9.07，v3 循环版为 6.44。v4 在放大静帧时仍可能露出局部接缝。

## 原片与 v3 循环版的对照

先按上面建立变量并重建正片，再按 [v3 说明](../v3/README.md) 生成 `vanishing-dog-v3-loop.mp4`。对照片取三者共同的 844 帧，按原速从头并排播放。上排统一显示大小，下排抵消背景位移。原片每轮 168.8 帧，另外两版均为 180 帧，越往后姿态越错开。比较外轮廓和内部遮挡请看按相位取样的 `vanishing-dog-v4-edges.png`。原片的前伸和髋部弧线更圆，v4 的肩髋、脚爪周围比 v3 干净，着地时部分轮廓仍较淡。纹理自相关半宽按同一显示尺度分别为 5.73、5.78、5.76 像素。v4 的笔触端部更圆、亮暗对比稍高。

```powershell
& $py -B "$src/compare_edges.py"
& $py -B "$src/overlap.py"
if (!(Test-Path "$a/comparison.mp4")) { & $py -B "$src/compare.py" }
& $py -B "$s/verify.py" "$a/comparison.mp4" --size 1920x952 --fps 60 --seconds 844/60
& $py -B "$s/profile_texture.py" examples/GPT-6.3-Astra-running-dog.mp4 "$d/vanishing-dog-v3-loop.mp4" $m --every 30
```

| 首轮解码指标 | v3 循环版 | v4 |
| --- | ---: | ---: |
| 对齐躯干，近侧后腿与躯干交界两侧的运动差 | 5.55 | 9.18 |
| 对齐背景，脚爪承重 | 4.33 | 6.18 |
| 对齐背景，腹下收腿 | 17.90 | 23.61 |
| 对齐背景，摆动 | 21.18 | 26.44 |

[overlap.py](overlap.py) 用关节变换对齐前后各两帧，取两次差分中较小者，在交界两侧各 8 像素的窄带求均值差，176 组取中位数。脚爪数据用 [compare_edges.py](compare_edges.py) 和上述 15 像素带。原片无精确部件标签，不套用这些数值。运动差反映分界信号强弱，不能直接换算成视觉清晰度。

### 重建三种试片

下列命令会创建各 180 帧的本地试片，背景仍按 900 帧设计。10 像素/帧的实验让脚爪承重运动差升至 10.44，但改变背景速度，收腿时降至 22.74。为保持与 v3 循环版一致，正片使用 10128 像素条带。

```powershell
& $py -B "$src/encode.py" "$a/edges-10128.mp4" --trial --sigma 0
& $py -B "$src/encode.py" "$a/soft-10128.mp4" --trial
& $py -B "$src/encode.py" "$a/soft-9000.mp4" --trial --period 9000
& $py -B "$src/compare_edges.py" "$a/soft-9000.mp4" --period 9000
& $py -B "$src/overlap.py" --trial "$a/edges-10128.mp4"
```
