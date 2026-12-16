# Optical Illusion Video

[![Release](https://img.shields.io/github/v/release/shines77/optical-illusion-video?label=release&color=111111)](https://github.com/shines77/optical-illusion-video/releases/latest) [![Stars](https://img.shields.io/github/stars/shines77/optical-illusion-video?style=flat&color=111111)](https://github.com/shines77/optical-illusion-video/stargazers)  [![License](https://img.shields.io/badge/license-MIT-111111)](LICENSE)<br>

| 简体中文 | [繁體中文](README.zh-TW.md) | [English](README.en.md) | [Français](README.fr.md) | [Español](README.es.md) | [Deutsch](README.de.md) | [Русский](README.ru.md) | [Ελληνικά](README.el.md) | [العربية](README.ar.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Tiếng Việt](README.vi.md) |

**让奔跑的狗在暂停时消失。** Optical Illusion Video 是一套供 AI Agent 使用的视错觉视频制作技能，支持运动显形、似动、旋转反转、透视、色彩和图案错觉。中英文技能版本均为 `1.0.0`。

**[观看原版《奔跑的狗》 · 播放后试着暂停](examples/GPT-6.3-Astra-running-dog.mp4)**

狗身上的彩色笔触随骨骼运动，背景笔触向左平移。两者的颜色、大小和密度分布接近。播放时，相邻笔触的共同运动勾勒出狗的轮廓。暂停后，运动线索消失。这是本项目复现该效果的方法。

## 快速开始

[简体中文 · optical-illusion-video](skills/optical-illusion-video/SKILL.md) · [English · optical-illusion-video-en](skills/optical-illusion-video-en/SKILL.md)

选择一个语言包。可以直接让 Agent 读取对应的 `SKILL.md`，也可以把整个技能目录复制到宿主的技能目录，例如 Codex 的 `~/.codex/skills/`。保留其中的脚本、参考资料和示例。

两套技能共用工作区 `examples/` 下的[原版参考片](skills/optical-illusion-video/examples/running-dog.md)。首次使用会校验文件大小和 SHA-256。完整仓库可离线复用原片。缺失时，简体中文请求优先从 Gitee 下载，其他语种或无法判断时优先从 GitHub 下载，失败后切换站点。脚本通过 raw 地址匿名下载。Python 共尝试 3 次，均失败后才检查 curl，缺少时尝试安装，再依次尝试两站。若仍无法下载，Agent 会提供两个仓库的 `examples/` 目录链接和保存路径。打开目录，点击 `GPT-6.3-Astra-running-dog.mp4` 即可进入文件页面下载。

也可以直接请 Agent 安装。

```text
请帮我安装 https://github.com/shines77/optical-illusion-video/tree/master/skills/optical-illusion-video 这个 skill 到当前仓库或空间。
```

如果无法访问 GitHub，请使用 Gitee（国内）地址安装。

```text
请帮我安装 https://gitee.com/shines77/optical-illusion-video/tree/master/skills/optical-illusion-video 这个 skill 到当前仓库或空间。
```

在支持技能的会话里输入下面的请求。

```text
$optical-illusion-video
一句话要求：帮我制作一个宽高比 1:1、分辨率 1080x1080、60 帧/秒、时长 15 秒的 MP4 视频，画面是一匹奔跑中的马。
```

也可以只发送技能名。Agent 会询问**动画效果和要求、视频规格、ImageGen 工具和模型、配乐制作方式**，展示参考片和可用选项，再确认作品名与版本。可指定 MCP、其他技能或选择不生图。要先审动作，可在请求中加上“先给我骨骼分镜，确认后再渲染”。

## 发布画幅与配乐

在 X（Twitter，x.com）、抖音、TikTok 和小红书等以手机浏览为主的平台发布这类视频时，推荐 **1:1** 方形画面。即使在电脑上，X 的阅读栏宽度也有限，方形画面能让奔跑的主体显示得更大。主要面向电脑端观看时，例如在哔哩哔哩（bilibili.com）发布，推荐 **16:9** 横屏。

选择由 Agent 配乐时，先收到独立的完整音频。每首试听确认后，Agent 才将选定的音轨合成到视频中。也可以只生成无音轨视频，由你自行配乐。

AAC · [奔狗](examples/vanishing-dog-square-v1.aac) · [奔马](examples/vanishing-gallop-square-v1.aac) · [配乐指南](skills/optical-illusion-video/references/bgm.md)

按[示例下载策略](skills/optical-illusion-video/examples/running-dog.md)用 `--asset bgm` 准备两首 AAC。由 Agent 配乐时预检加 `--with-audio`，检查 AAC 编码器。自行配乐可跳过。示例 v1 编号与成片版本独立。

建议选择欢快、节奏鲜明的背景音乐（BGM）。吉他切分、弹跳的贝斯或鼓组的收放都能带出律动。可对照[配乐指南](skills/optical-illusion-video/references/bgm.md)听两首参考的差异，让重拍呼应落脚动作，循环时保持节拍连贯。

## 从骨骼分镜到成片

[奔狗 v5](skills/optical-illusion-video/references/running-dog.md) 沿用 v4 的骨架，改用斜切笔触。[奔马 v5](skills/optical-illusion-video/references/gallop-v5.md) 为 38 个部件绑定独立贴图，让近侧腿盖住肩髋，并根据落蹄时相对背景的位移为每只蹄选定一块纹理。两套示例均可独立重建与验证。

视频默认无缝循环。若原速和时长冲突，Agent 会列出可选时长与变速幅度，等你决定。[奔狗 v4 分镜](skills/optical-illusion-video/examples/vanishing-dog-v4/rig-board.png) 与 v5 共用，15 秒包含 5 轮，每轮 180 帧。31 个部件分别绑定纹理，只平滑贴图交界。验证时分开检查外轮廓、内部遮挡、暂停接缝和解码后的首尾过渡。

以奔马为例，v3 把笔触固定在各骨段的局部坐标里。v4 增加固定骨长、逆运动学和落蹄约束。下图直接取自渲染用的姿态函数。青绿和橙色分别表示近侧和远侧，白色表示主轴与尾巴。检查完分镜和整个动作周期后，再绑定纹理、试渲染并验证成片。

[v3 骨骼与局部纹理](skills/optical-illusion-video/references/skeletal-animation.md) · [v4 骨骼分镜与落蹄约束](skills/optical-illusion-video/references/gallop-v4.md)

![奔马 v5 骨骼分镜与分层](skills/optical-illusion-video/examples/vanishing-gallop-v5/rig-board.png)

制作需要 Python 3.10+、NumPy、OpenCV、FFmpeg、ffprobe 和 libx264。在仓库根目录执行以下命令可只读检查依赖和下一版号。移除 `--check-only` 后，预检脚本会尝试安装缺失依赖。

```sh
python -B skills/optical-illusion-video/scripts/preflight.py --check-only
python -B skills/optical-illusion-video/scripts/version.py vanishing-dog
```

## 输出和版本管理

从[作品索引](output/README.md)进入[消失的奔马](output/vanishing-gallop/README.md)和[奔跑的狗](output/vanishing-dog/README.md)，查看各版提示词、参数和复现命令。按源码重建原版，改写提示词并选择新版本制作变体。[第二版反推提示词](docs/reverse-prompt.md#v2)提供中英文项目要求，涵盖从分镜到双语技能的完整流程，首版原文仍可查阅。

Git 保存索引、作品 README、各版源码、必要参数和选定分镜。成片、试片、缓存与可重建素材保留在本地。新拉取的仓库通过 `source/vN/` 接续编号，续做已确认分镜时沿用原版号。

```text
output/
├── README.md
└── vanishing-dog/
    ├── README.md
    ├── source/v1/
    ├── analysis/v1/rig-board.png
    ├── assets/v1/                 （按需生成）
    └── vanishing-dog-v1.mp4       （本地成片）
```

## 项目仓库

- `GitHub`：[https://github.com/shines77/optical-illusion-video](https://github.com/shines77/optical-illusion-video)
- `Gitee` ：[https://gitee.com/shines77/optical-illusion-video](https://gitee.com/shines77/optical-illusion-video)

## 开源协议

代码与文档由 [shines77](mailto:gz_shines@msn.com) 按 [MIT 许可证](LICENSE)发布。两首 AAC 采用 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)。参考 MP4 由原权利人保留权利，本项目未另行授权。

[示例媒体许可](examples/README.md) · [更新日志](CHANGELOG.md)
