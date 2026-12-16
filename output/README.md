# 作品与版本索引

各作品的 README 保存可复制的技能提示词、版本变更、源码入口和复现命令。旧版提示词按当时的要求和已有脚本整理，使用当前技能名及[原片路径](../examples/GPT-6.3-Astra-running-dog.mp4)。若要复现特定一版，请直接运行该版源码。提示词适合重新创作，生成结果可能不同。

| 作品与提示词 | 已完成 | 制作中 | 分镜 |
| --- | --- | --- | --- |
| [消失的奔马](vanishing-gallop/README.md) | [v1](vanishing-gallop/source/v1/)、[v2](vanishing-gallop/source/v2/)、[v3](vanishing-gallop/source/v3/)、[v4](vanishing-gallop/source/v4/)、[v5](vanishing-gallop/source/v5/README.md) | 无 | [v5 分镜](vanishing-gallop/analysis/v5/rig-board.png) · [分层对照](vanishing-gallop/analysis/v5/layers.png) |
| [奔跑的狗](vanishing-dog/README.md) | [v1](vanishing-dog/source/v1/)、[v2](vanishing-dog/source/v2/)、[v3](vanishing-dog/source/v3/README.md)（含 15 秒循环版）、[v4](vanishing-dog/source/v4/README.md)、[v5](vanishing-dog/source/v5/README.md) | 无 | [v5 沿用 v4 分镜](vanishing-dog/analysis/v5/rig-board.png) · [原片与 v3、v4 分层对照](vanishing-dog/analysis/v4/layers.png) |
| [奔跑的狗 · 1080×1080](vanishing-dog-square/README.md) | [v1 无声](vanishing-dog-square/source/v1/camera.json) · [v2 配乐《晴天小步》](vanishing-dog-square/source/v2/score.py) · [v3《霓虹追球》](vanishing-dog-square/source/v3/score.py) · [v4《街角巡游》](vanishing-dog-square/source/v4/score.py) · [v5《街角小跑》](vanishing-dog-square/source/v5/score.py) | 无 | [沿用原作 v5](vanishing-dog/analysis/v5/rig-board.png) |
| [奔跑的狗 · 1280×720](vanishing-dog-720p/README.md) | [v1](vanishing-dog-720p/source/v1/camera.json) | 无 | [沿用原作 v5](vanishing-dog/analysis/v5/rig-board.png) |
| [奔跑的狗 · 720×1280](vanishing-dog-portrait/README.md) | [v1](vanishing-dog-portrait/source/v1/camera.json) | 无 | [沿用原作 v5](vanishing-dog/analysis/v5/rig-board.png) |
| [消失的奔马 · 1080×1080](vanishing-gallop-square/README.md) | [v1 无声](vanishing-gallop-square/source/v1/camera.json) · [v2 配乐《逐风》](vanishing-gallop-square/source/v2/score.py) · [v3《极速升空》](vanishing-gallop-square/source/v3/score.py) · [v4《踏风回弹》](vanishing-gallop-square/source/v4/score.py) · [v5《踏拍疾行》](vanishing-gallop-square/source/v5/score.py) | 无 | [沿用原作 v5](vanishing-gallop/analysis/v5/rig-board.png) |
| [消失的奔马 · 1280×720](vanishing-gallop-720p/README.md) | [v1](vanishing-gallop-720p/source/v1/camera.json) | 无 | [沿用原作 v5](vanishing-gallop/analysis/v5/rig-board.png) |
| [消失的奔马 · 720×1280](vanishing-gallop-portrait/README.md) | [v1](vanishing-gallop-portrait/source/v1/camera.json) | 无 | [沿用原作 v5](vanishing-gallop/analysis/v5/rig-board.png) |

奔狗和奔马的方形版、横版、竖版均为 60 fps、15 秒循环。六个作品的 v1 均为无声版，共用[画幅渲染器](render_variant.py)与[运动检查脚本](check_variant.py)。两个方形版的 v2 至 v5 保留 v1 视频流，各自使用独立乐谱和[合成脚本](soundtrack.py)。v3 使用[电子舞曲合成](dance.py)，v4 参考两首 AAC 重新编曲，使用[放克配器与混音](groove.py)。v5 用[试听脚本](preview_music.py)单独导出 WAV，逐首确认后才封装成片。同一动物的三个画幅共用一套 1K 封面，详见[奔狗封面提示词](vanishing-dog-square/source/v1/covers.json)和[奔马封面提示词](vanishing-gallop-square/source/v1/covers.json)。

## 重新拉取后使用

1. 在仓库根目录运行 `python -B skills/optical-illusion-video/scripts/preflight.py`。需要 Python 3.10+、NumPy、OpenCV、FFmpeg、ffprobe 和 libx264。所有视频画面均由程序生成。单独的宣传封面使用 ChatGPT ImageGen。
2. 在上表打开作品，按说明选择版本，用预检返回的解释器运行脚本。成片在本地生成，默认文件名为 `{video_title}-vN.mp4`。代码和种子可复现动作与纹理，编码环境不同可能导致文件字节不同。
3. 新创作前用 `python -B skills/optical-illusion-video/scripts/version.py vanishing-dog` 查询下一个空闲号。它也读取 `source/vN/`，即使本地没有视频也能接续编号。续做待确认的分镜沿用原版号，无需再次预留。

## 归档约定

- 新增作品时更新本表。在 `{video_title}/README.md` 按版本追加自包含的调用提示词、参考输入、规格、生成方式、关键参数、运行和验证命令、审核状态。保留历史条目。
- 每版源码、依赖说明和必要的小型参数放在 `source/vN/`。本仓库通过 [.gitignore](../.gitignore) 按类型放行。新增源码格式或无法重建的素材时，审核分发权限和大小，再精确放行必要文件。提交前用 `git status -uall` 核对。
- `analysis/vN/rig-board.png` 和选定的分层图可随源码分发。成片、试片、生成帧、缓存、压缩备份、一般诊断与可重建素材保留在本地。历史说明中标注“本地”的文件不随 Git 分发。
