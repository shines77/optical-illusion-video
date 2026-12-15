# 奔跑的狗 v5 · 斜切笔触、承重与静帧接缝

[作品提示词](../../README.md) · [沿用的 v4 分镜](../../analysis/v5/rig-board.png) · [原始参考片](../../../../examples/GPT-6.3-Astra-running-dog.mp4)

成片为 `vanishing-dog-v5.mp4`，1920×1080、60 fps、15 秒、无声 H.264、yuv420p、BT.709、CRF 15。每轮 180 帧，循环五轮。种子 77。代码直接生成笔触，无外部图像依赖。

## 三项调整

- [骨架核验](compare_poses.py) 对比 v4 的 180 个相位，所有关节和 4× 可见层图逐点相同。沿用同一份 `swing.npz`、掌面滚动与 31 个部件的局部坐标。
- [纹理](render.py) 把圆头短线换成多层斜切色块，笔轴决定端部、宽度及弯曲，重复周期和相邻条带不重新随机。覆盖权重的平滑 σ 从 2.0 调为 2.8 像素，半径 9 像素。只调整各层在边界的混合权重。
- 承重爪仍按原轨迹每帧向左移动约 12.004 像素。两条首轮试片固定姿态与斜切笔触，分别采用每帧 11.2533 和 10 像素的背景速度，脚爪承重边界运动差分别为 5.54 和 9.65。选择 10，背景一片滚动 9000 像素。正片略增底色亮度和笔宽，背景相对速度约 2 像素/帧。

## 从仓库根目录重建

预留约 2 GB 临时磁盘空间。编码拒绝覆盖同名视频。独立重建正片仅需本版目录里的文件。

```powershell
$s = 'skills/optical-illusion-video/scripts'
$py = (python -B "$s/preflight.py" | ConvertFrom-Json).python
$d = 'output/vanishing-dog'
$p = "$d/source/v5"
$a = "$d/analysis/v5"
$m = "$d/vanishing-dog-v5.mp4"
New-Item -ItemType Directory -Force -Path $a | Out-Null
if (!(Test-Path $m)) { & $py -B "$p/encode.py" $m }
& $py -B "$s/verify.py" $m --size 1920x1080 --fps 60 --seconds 15
& $py -B "$p/check.py" $m --json "$a/check.json" --diagnostic "$a/diagnostic.jpg"
```

保留原始参考片、v4 源码与 [v4 成片](../v4/README.md) 后可重建对照。

```powershell
& $py -B "$p/compare_poses.py"
& $py -B "$p/compare_edges.py"
& $py -B "$p/overlap.py"
if (!(Test-Path "$a/comparison.mp4")) { & $py -B "$p/compare.py" }
& $py -B "$s/verify.py" "$a/comparison.mp4" --size 1920x952 --fps 60 --seconds 844/60
& $py -B "$s/profile_texture.py" examples/GPT-6.3-Astra-running-dog.mp4 "$d/vanishing-dog-v4.mp4" $m --every 30
```

## 解码结果

`comparison.mp4` 按三者共同的 844 帧原速播放，上排为原片、v4、v5，下排抵消各自的背景平移。原片每轮约 168.8 帧，两版均为 180 帧。姿态会逐渐错开，比较前腿和髋部请看按相位取样的 `vanishing-dog-v5-edges.png`。`texture-comparison.png` 为静帧局部。

| 量 | 原版 | v4 | v5 |
| --- | ---: | ---: | ---: |
| 整片灰度均值 | 53.39 | 54.39 | 52.95 |
| 灰度标准差 | 41.72 | 43.16 | 42.96 |
| 同尺度自相关半宽（像素） | 5.73 | 5.76 | 5.64 |
| 承重边界运动差 | — | 6.18 | 9.74 |
| 腹下收腿运动差 | — | 23.61 | 22.27 |
| 摆动运动差 | — | 26.44 | 25.82 |
| 后腿与躯干交界运动差 | — | 9.18 | 8.35 |
| 暂停外缘灰度突变 | — | 9.22 | 7.73 |
| 暂停内部分界灰度突变 | — | 9.07 | 7.63 |

纹理每 30 帧取样，原片按 1680/1206 换算。原片缺少真实部件标签，不估算分部指标。脚爪与髋部按 v4 方法测首轮。静帧每 5 帧取样，计算跨边界的水平及垂直相邻像素灰度绝对差，再对各帧均值取中位数。v5 同层基准为 6.19。暂停时接缝信号变弱，放大后仍可能看见局部交界。承重更分明，髋部和腹下收腿信号略弱。结果来自解码、差分与抽帧检查。

## 编码接缝与试片

初次编码 `--auto-gop --crf 16` 的末首帧背景补偿差超过既有检查范围，存于本地 `analysis/v5/auto-gop/`。最终 [编码器](encode.py) 每 180 帧插入关键帧，关闭场景切分，CRF 改为 15。虚拟第 900 帧与首帧相同。解码后片内四次跨轮补偿差为 9.98–10.01，片尾到片头为 10.10。共解码 900 帧，检查通过。`loop-join.mp4` 仅展示片尾接片头各一秒。

复现实验时用 `--trial --study --auto-gop --crf 16` 配合 `--period 9000` 或 `--period 10128`，输出到空闲路径。将试片路径与对应的 `--period` 传给 [边界检查](compare_edges.py)。短试片只取一轮，背景按完整 900 帧设计。
