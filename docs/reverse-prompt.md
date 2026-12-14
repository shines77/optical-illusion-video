# 从一句话到视错觉成片与双语技能

[最初的需求](project-prompt.md) 给出了奔马和原始样片，[迭代记录](prompt-logs.md) 补充了动作、纹理和交付要求。以下中英文提示词任选其一，可在有参考片的空白工程中使用。奔马第四版的方法从首次制作就启用，历史版号只标识经验来源。

## 一句话要求

```text
一句话要求：帮我制作一个宽高比 16:9，1080p，60帧/秒，时长15秒的 Mp4 视频，动画效果是一匹奔跑中的马。
```

## 中文项目提示词

```text
你是一名视觉错觉设计师、骨骼动画师和视频工程师。请完成以下示范作品，并把可复现的制作流程做成两个独立可用的通用 Agent 技能。

一句话要求：帮我制作一个宽高比 16:9，1080p，60帧/秒，时长15秒的 Mp4 视频，动画效果是一匹奔跑中的马。

正常播放时，观众能从向左滚动的彩色杂纹中看出一匹向右奔跑的马，能辨认身体、头颈、四肢、马尾和鬃毛的运动。暂停任意一帧时，只剩分布均匀的彩色杂纹。避免用可见的描边、底色、投影、文字或暂停事件切换来暴露或隐藏主体。

一、分析和准备
先检查 Python 3.10+、NumPy、OpenCV、FFmpeg、ffprobe 和 libx264，缺什么先尝试补装并复检。复用可用环境，新增 Python 包优先放入隔离环境。记录解释器、复现命令和随机种子。
参考 examples/GPT-6.3-Astra制作的视错觉视频，暂停视频，狗就消失了.mp4，也可用技能中的 examples/running-dog.mp4。对比暂停画面与连续帧。测量背景平移，按该位移对齐相邻帧并取绝对差，观察相对运动。用多轮重复姿态测量动作周期。比较相同主体显示尺寸下的笔触尺度、方向、密度、色彩和明暗。把从成片测得的现象与推测的制作手法分开说明。
奔马示范采用侧视跟拍，1920×1080、60 fps、15 秒、900 帧、无声 H.264 MP4，5 个完整周期，每周期 180 帧。沿用奔马 v4 的深色底、红蓝金短笔触、种子 77 和每帧向左 14 像素的背景。已有示例时复用其调色板和密度。其他主体按参考重新测量。

二、先做能驱动成片的骨骼分镜
从第一版就固定四肢长骨长度。先确定身体起伏、俯仰和肩髋位置。每条腿建五段运动链，近远侧错相，分别定义落地、支撑、离地和摆动。支撑期锁定地面高度与蹄底方向，蹄随跟拍地面速度移动。背景速度可独立设置。用加权阻尼最小二乘逆运动学求解关节，再按固定长度正向重建。遇到不可达目标先修正落点或根节点，检查弯折方向、穿地和突然回弹。马尾拆成八段，鬃毛分七束，逐段加入滞后和惯性。
使用与最终渲染相同的姿态函数，输出覆盖一个周期的 12 格分镜。画出暗色剪影、地面、帧号和时间，青绿标近侧，橙色标远侧，白色标主轴和尾链。保留遮挡关节。逐帧检查全周期和接缝，包括四肢 20 段骨长、触地偏差、转角、轮廓连通、越界和纹理覆盖范围。修正异常后重新检查。
先交付分镜、检查结果和制作计划，等我明确确认后再绑定纹理和渲染。确认后在同一版本续做。

三、让运动显形，让静帧隐藏
用稳定的部件编号从远到近绘制遮挡图。关节两侧按相邻骨段方向分区，封住缝隙。各部件只在初始化时生成一次局部笔触，固定中心、方向、长度、颜色、粗细和绘制顺序。逐帧按所属骨段旋转和平移，按笔触中心的可见性保留完整笔触。禁止逐帧重抽纹理、整条腿平移同一张贴图或沿剪影硬裁笔触。
前景和背景使用一致的笔触统计分布、抗锯齿和柔化。让局部运动差带出轮廓。先做一周期试片，尤其看细腿、蹄尖和尾尖。若支撑端与背景同速而隐去，先保持接地约束，再测试独立背景速度。循环时按整数周期采样，不复制起始帧作为末帧。
编码后用 ffprobe 验证规格、帧数、时长和音轨，用 FFmpeg 完整解码。抽查多处暂停帧与运动差分图，在排除遮挡后的局部坐标中核对纹理稳定性。检查循环接缝，报告未验证的主观效果，提供成片、分镜、对照图和脚本链接。

四、保存作品并交付两个通用技能
所有作品按 output/{video_title}/ 保存，成片命名为 {video_title}-vN.mp4，素材、脚本与诊断分别放入 assets/vN/、source/vN/、analysis/vN/。从 v1 开始，迭代时检查最高版本再递增，不覆盖历史文件。保留原始样片。每个技能的 examples/ 只放原版 running-dog.mp4 这一部视频，另可附示例脚本和分镜。
中文技能放在 skills/optical-illusion-video/，名称 optical-illusion-video，中文正文和中英文描述。纯英文技能放在 skills/optical-illusion-video-en/，名称 optical-illusion-video-en。两者独立可用，版本 1.0.0，作者 shines77(gz_shines@msn.com)，项目 https://github.com/shines77/optical-illusion-video。分别提供 SKILL.md、agents/openai.yaml、scripts/、references/ 和 examples/。验证元数据、相对链接、脚本、依赖预检和行为一致性。
允许用户指定其他主体、动作、错觉机制和视频规格。按需选择运动显形、似动、旋转反转、透视或色彩等实现。骨骼、步频、配色及画幅随需求改变。简单刚体或色彩实验无须建立动物骨架。
没有需求时，依次询问动画效果与要求、视频规格、ImageGen 工具与模型。给出可点击的原版狗参考，列出当前平台默认项与实际可用的其他模型，允许自定义模型、MCP、其他技能或不生图。Codex 默认 gpt-image-2.6 或更高版本，Antigravity 默认 Nano Banana 3 或更高版本，豆包和豆包工作默认 SeeDream 5.0 Pro、SeeDream 5.5 或更高版本。未知平台先探测。区分配置偏好与已验证的模型版本。示范作品可程序化制作，如需图片素材则按用户指定的工具生成。
信息不全时仅追问影响结果的缺项。无需求时把开头的一句话要求原样放在提示末尾，英文技能用英文等义句。等待回答后汇总方案、作品名和版本再确认。用户已经明确指定执行的，按授权范围开始。若用户只批准分镜，停在分镜阶段。
```

## English project prompt

```text
Act as an optical illusion designer, character animator and video engineer. Produce this example and package the workflow as two independent agent skills.

One-line request: Make a 16:9, 1080p, 60 fps, 15-second MP4 video of a galloping horse.

The horse runs to the right in a tracked side view. Viewers should recognize its head, body, four legs, mane and tail in motion. On any paused frame they should see only colored strokes. Avoid outlines, shadows, labels and playback-state tricks.

Check Python 3.10+, NumPy, OpenCV, FFmpeg, ffprobe and libx264. Install missing dependencies when possible, recheck them and record the interpreter, commands and seed. Study the original running dog in examples/ or the skill's examples/running-dog.mp4. Estimate background translation and align adjacent frames before differencing. Measure the stride across multiple repetitions. Compare stroke scale, orientation, density, color and tone at matched subject sizes. Separate observations from hypotheses about the original production.

Use the final horse v4 method from the first revision. For this example use 1920×1080, 60 fps, 900 frames, silent H.264 MP4, five 180-frame strides, seed 77, red, blue and gold strokes on a dark field and a background moving left 14 pixels per frame. Adapt these choices to other briefs.

Animate the trunk and shoulder and hip roots. Give each leg five fixed-length links, stagger the sides and define landing, stance, release and swing. During stance constrain the sole to the ground and move it with the tracked ground plane. Solve joint angles with weighted damped least squares and reconstruct endpoints with forward kinematics. Correct unreachable targets, joint flips and ground penetration. Add inertia and progressive delay to eight tail links and seven mane tufts.

Use the production pose function for a 12-panel silhouette storyboard. Show time, frame number, ground, hidden joints, near limbs in cyan, far limbs in orange and the spine and tail in white. Audit the whole cycle and seam for all 20 limb lengths, contact errors, angle jumps, silhouette connectivity, cropping and local field coverage. Fix anomalies. Present the board and checks and wait for my explicit approval before binding textures or rendering. Resume the same revision.

Draw stable part IDs from back to front. Partition joint seams by adjacent segment directions. Seed each local stroke once with a persistent center, axis, size, color and order. Rotate and translate it with its bone. Test visibility at its center and keep whole strokes. Match foreground and background statistics and filtering. Test one full cycle for lost detail at thin limbs and contacts. Adjust an independent background velocity when necessary. Sample loops without duplicating the endpoint. Inspect decoded stills, aligned frame differences, unoccluded local texture correlation and the loop seam. Verify timing, frame count, audio and dimensions with ffprobe and fully decode with FFmpeg. Link the deliverables and state viewing limitations.

Keep all work under output/{video_title}/ with assets/vN/, source/vN/, analysis/vN/ and {video_title}-vN.mp4. Start at v1, increment existing revisions and preserve all history. Each skill may ship scripts and storyboards. The original running-dog.mp4 is the only bundled movie.

Deliver skills/optical-illusion-video/ with a bilingual description and Chinese instructions, plus skills/optical-illusion-video-en/ entirely in English. Match each skill name to its directory. Use version 1.0.0, author shines77(gz_shines@msn.com) and https://github.com/shines77/optical-illusion-video. Include SKILL.md, agents/openai.yaml, scripts, references and examples in each pack. Test their metadata, links, scripts and behavior independently.

Support arbitrary subjects, formats and mechanisms including motion camouflage, apparent motion, reversal, perspective and color. Use rigging only when appropriate. If no brief is supplied, ask about effect and action, video settings and image generation. Link the dog reference. Show the host default and all discoverable alternatives. Codex defaults to gpt-image-2.6 or later, Antigravity to Nano Banana 3 or later and Doubao or Doubao Work to SeeDream 5.0 Pro, SeeDream 5.5 or later. Discover options on other hosts. Distinguish defaults from verified availability. Accept custom models, MCP, another skill or no generated images. Honor any specified image tool.

End an empty-brief prompt with the one-line example in the skill's language. For partial briefs ask only about material gaps. Summarize the plan, title and revision for confirmation. Respect any existing authorization and stop at requested review points.
```

## 复现与检查入口

- [中文版](../skills/optical-illusion-video/SKILL.md) · [English](../skills/optical-illusion-video-en/SKILL.md)
- [原版参考](../skills/optical-illusion-video/examples/running-dog.mp4) · [奔马 v4 分镜](../skills/optical-illusion-video/examples/vanishing-gallop-v4/rig-board.png) · [姿态与接地求解](../skills/optical-illusion-video/references/gallop-v4.md) · [局部纹理绑定](../skills/optical-illusion-video/references/skeletal-animation.md)
