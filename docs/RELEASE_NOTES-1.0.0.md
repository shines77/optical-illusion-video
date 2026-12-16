# Optical Illusion Video 1.0.0

让观众在播放时看见奔跑的动物，暂停后只看见杂色纹理。这个版本把从骨骼分镜到循环成片的流程整理为两套可独立使用的技能，也可以根据需求制作其他视错觉。

## 开始使用

从[中文技能](https://github.com/shines77/optical-illusion-video/tree/master/skills/optical-illusion-video)或[英文技能](https://github.com/shines77/optical-illusion-video/tree/master/skills/optical-illusion-video-en)选择一套，保留整个目录。可让 Agent 读取其中的 `SKILL.md`，或安装到宿主的技能目录。仅输入技能名时，Agent 会询问动画效果、视频规格、生图工具和配乐方式。

```text
$optical-illusion-video
一句话要求：帮我制作一个宽高比 1:1、分辨率 1080x1080、60 帧/秒、时长 15 秒的 MP4 视频，画面是一匹奔跑中的马。
```

## 本版重点

- 使用固定骨长、关节约束和分层纹理，检查交叉遮挡、足端接地及暂停后的边缘。默认无缝循环，无法同时满足原速与时长时先确认取舍。
- 可先审核分镜。选择 Agent 配乐时，逐首试听并确认完整音频后再合成。也可只生成无音轨视频。
- [作品索引](https://github.com/shines77/optical-illusion-video/tree/master/output)提供方形、横版和竖版示例。方形奔狗和奔马 v5 均为 1080×1080、60 fps、15 秒。Git 保留源码、提示词与选定分镜，生成的成片和试听稿留在本地。

## 环境与许可

需要 Python 3.10+、NumPy、OpenCV、FFmpeg、ffprobe 和 libx264。配乐时预检使用 `--with-audio`。完整仓库可离线复用示例，单独安装的技能按需从 GitHub 或 Gitee 获取。

代码和文档采用 [MIT](https://github.com/shines77/optical-illusion-video/blob/master/LICENSE)。两首参考 AAC 采用 CC BY-SA 4.0，原版 MP4 由原权利人保留权利，本项目未另行授权。详见[媒体许可](https://github.com/shines77/optical-illusion-video/tree/master/examples)。
