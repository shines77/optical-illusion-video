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
参考 `examples/GPT-6.3-Astra-running-dog.mp4`。对比暂停画面与连续帧。测量背景平移，按该位移对齐相邻帧并取绝对差，观察相对运动。用多轮重复姿态测量动作周期。比较相同主体显示尺寸下的笔触尺度、方向、密度、色彩和明暗。把从成片测得的现象与推测的制作手法分开说明。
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
中文技能放在 skills/optical-illusion-video/，名称 optical-illusion-video，中文正文和中英文描述。纯英文技能放在 skills/optical-illusion-video-en/，名称 optical-illusion-video-en。两者独立可用，版本 1.0.0，作者 shines77(gz_shines@msn.com)，项目 `https://github.com/shines77/optical-illusion-video`。分别提供 SKILL.md、agents/openai.yaml、scripts/、references/ 和 examples/。验证元数据、相对链接、脚本、依赖预检和行为一致性。
允许用户指定其他主体、动作、错觉机制和视频规格。按需选择运动显形、似动、旋转反转、透视或色彩等实现。骨骼、步频、配色及画幅随需求改变。简单刚体或色彩实验无须建立动物骨架。
没有需求时，依次询问动画效果与要求、视频规格、ImageGen 工具与模型。给出可点击的原版狗参考，列出当前平台默认项与实际可用的其他模型，允许自定义模型、MCP、其他技能或不生图。Codex 默认 gpt-image-2.6 或更高版本，Antigravity 默认 Nano Banana 3 或更高版本，豆包和豆包工作默认 SeeDream 5.0 Pro、SeeDream 5.5 或更高版本。未知平台先探测。区分配置偏好与已验证的模型版本。示范作品可程序化制作，如需图片素材则按用户指定的工具生成。
信息不全时仅追问影响结果的缺项。无需求时把开头的一句话要求原样放在提示末尾，英文技能用英文等义句。等待回答后汇总方案、作品名和版本再确认。用户已经明确指定执行的，按授权范围开始。若用户只批准分镜，停在分镜阶段。
```

## English project prompt

```text
Act as an optical illusion designer, character animator and video engineer. Produce this example and package the workflow as two independent agent skills.

One-line request: Make a 16:9, 1080p, 60 fps, 15-second MP4 video of a galloping horse.

The horse runs to the right in a tracked side view. Viewers should recognize its head, body, four legs, mane and tail in motion. On any paused frame they should see only colored strokes. Avoid outlines, shadows, labels and playback-state tricks.

Check Python 3.10+, NumPy, OpenCV, FFmpeg, ffprobe and libx264. Install missing dependencies when possible, recheck them and record the interpreter, commands and seed. Study the original running dog in `examples/GPT-6.3-Astra-running-dog.mp4`. Estimate background translation and align adjacent frames before differencing. Measure the stride across multiple repetitions. Compare stroke scale, orientation, density, color and tone at matched subject sizes. Separate observations from hypotheses about the original production.

Use the final horse v4 method from the first revision. For this example use 1920×1080, 60 fps, 900 frames, silent H.264 MP4, five 180-frame strides, seed 77, red, blue and gold strokes on a dark field and a background moving left 14 pixels per frame. Adapt these choices to other briefs.

Animate the trunk and shoulder and hip roots. Give each leg five fixed-length links, stagger the sides and define landing, stance, release and swing. During stance constrain the sole to the ground and move it with the tracked ground plane. Solve joint angles with weighted damped least squares and reconstruct endpoints with forward kinematics. Correct unreachable targets, joint flips and ground penetration. Add inertia and progressive delay to eight tail links and seven mane tufts.

Use the production pose function for a 12-panel silhouette storyboard. Show time, frame number, ground, hidden joints, near limbs in cyan, far limbs in orange and the spine and tail in white. Audit the whole cycle and seam for all 20 limb lengths, contact errors, angle jumps, silhouette connectivity, cropping and local field coverage. Fix anomalies. Present the board and checks and wait for my explicit approval before binding textures or rendering. Resume the same revision.

Draw stable part IDs from back to front. Partition joint seams by adjacent segment directions. Seed each local stroke once with a persistent center, axis, size, color and order. Rotate and translate it with its bone. Test visibility at its center and keep whole strokes. Match foreground and background statistics and filtering. Test one full cycle for lost detail at thin limbs and contacts. Adjust an independent background velocity when necessary. Sample loops without duplicating the endpoint. Inspect decoded stills, aligned frame differences, unoccluded local texture correlation and the loop seam. Verify timing, frame count, audio and dimensions with ffprobe and fully decode with FFmpeg. Link the deliverables and state viewing limitations.

Keep all work under output/{video_title}/ with assets/vN/, source/vN/, analysis/vN/ and {video_title}-vN.mp4. Start at v1, increment existing revisions and preserve all history. Each skill may ship scripts and storyboards. The original running-dog.mp4 is the only bundled movie.

Deliver skills/optical-illusion-video/ with a bilingual description and Chinese instructions, plus skills/optical-illusion-video-en/ entirely in English. Match each skill name to its directory. Use version 1.0.0, author shines77(gz_shines@msn.com) and `https://github.com/shines77/optical-illusion-video`. Include SKILL.md, agents/openai.yaml, scripts, references and examples in each pack. Test their metadata, links, scripts and behavior independently.

Support arbitrary subjects, formats and mechanisms including motion camouflage, apparent motion, reversal, perspective and color. Use rigging only when appropriate. If no brief is supplied, ask about effect and action, video settings and image generation. Link the dog reference. Show the host default and all discoverable alternatives. Codex defaults to gpt-image-2.6 or later, Antigravity to Nano Banana 3 or later and Doubao or Doubao Work to SeeDream 5.0 Pro, SeeDream 5.5 or later. Discover options on other hosts. Distinguish defaults from verified availability. Accept custom models, MCP, another skill or no generated images. Honor any specified image tool.

End an empty-brief prompt with the one-line example in the skill's language. For partial briefs ask only about material gaps. Summarize the plan, title and revision for confirmation. Respect any existing authorization and stop at requested review points.
```

## 复现与检查入口

- [中文版](../skills/optical-illusion-video/SKILL.md) · [English](../skills/optical-illusion-video-en/SKILL.md)
- [原版参考](../examples/GPT-6.3-Astra-running-dog.mp4) · [奔马 v4 分镜](../skills/optical-illusion-video/examples/vanishing-gallop-v4/rig-board.png) · [姿态与接地求解](../skills/optical-illusion-video/references/gallop-v4.md) · [局部纹理绑定](../skills/optical-illusion-video/references/skeletal-animation.md)

---

<a id="v2"></a>

## 第二版反推提示词（v2）

这一版可单独复制。上文保留最初的 v4 制作方案。本版把奔狗 v2–v5 和奔马 v5 的经验用于第一次制作，重点是接地、遮挡、贴图边缘与解码后的循环。提示词版号、作品版号和技能版本彼此独立。

### 中文项目提示词 v2

```text
你是一名视觉错觉设计师、骨骼动画师和视频工程师。请先完成下面的示范作品，再把方法整理为两个独立可用的通用 Agent 技能。空白项目也应能按照本提示词开始制作。

一句话要求：帮我制作一个宽高比 1:1、分辨率 1080x1080、60 帧/秒、时长 15 秒的 MP4 视频，画面是一匹奔跑中的马。

目标是“播放显形、暂停消失”。侧面跟拍一匹向右奔跑的马，头颈、躯干、四肢、鬃毛与尾巴在运动中可辨。暂停任意一帧，应尽量只见深底红蓝金杂纹。全片只用正常视频帧，不使用描边、阴影、文字、播放器事件或暂停换图。优先用程序化骨架和纹理。如需额外图片素材，使用 ChatGPT ImageGen，记录实际可核实的版本。

一、先准备环境、参考和版号
检查 Python 3.10+、NumPy、OpenCV、FFmpeg、ffprobe 与 libx264，优先复用可用环境，缺失时尝试安装并复检。Python 包优先隔离安装。记录解释器、依赖、种子和命令。
以工作区 examples/GPT-6.3-Astra-running-dog.mp4 为参考。缺失时按下文的原片策略取得。分析多组连续帧和暂停帧，测背景平移并对齐相邻帧取绝对差，分别估计步态周期、支撑点速度与背景速度。按相同显示尺寸比较笔触方向、密度、灰度分位数和纹理自相关半宽。只把能测到的现象当作事实，分开说明关于原作者骨架的推断。
使用 output/vanishing-gallop-square/。先检查已有源码和成片，新作品从 v1 开始，已有作品按下一空闲版号制作，保留历史版本。输出 1:1、1080x1080、60 fps、15 秒、900 帧的 H.264 MP4。步态共 5 轮，每轮 180 帧，种子 77。
本例的姿态、贴图、接地坐标和位移均以缩放前的工作画布为准。按整轮动作范围取景，向上下延展连续背景。原生前景下移 350 像素，从 x=86、y=0 起取 1680×1680，合成后等比缩至 1080x1080。画面和位移同步缩放 9/14，背景在成片中每帧左移 9 像素。检查所有相位的头尾和四蹄是否完整入画。

二、先交付分镜，等我确认
从首版起用同一套姿态函数驱动分镜和成片。先定脊柱起伏、俯仰、肩髋轨迹和两侧相位差。每腿五段定长骨链，依次定义落地、支撑、离地和摆动。用加权阻尼最小二乘逆运动学求解，再正向重建。支撑时锁蹄底高度和方向，本例地面 y=933，承重蹄每帧左移约 10.31 像素。前伸时允许自然接近伸直，避免关节反折或突然锁死。只在摆动期平滑错开蹄端，再解骨链。八段马尾、七束鬃毛逐段滞后。
用稳定部件编号从远到近画出尾、远侧腿、整块躯干、鬃毛、头颈和近侧腿。近侧腿覆盖肩髋，远侧腿进入躯干后方。躯干沿用同一局部坐标，关节交界按相邻骨段分区。
输出 12 格分镜，标注帧号、时间、地面、主轴、近远侧和被遮挡关节。另给分层图，重点看 F030 后摆、F075 腹下交叉、F103 着地、F158 前伸。遍历 180 帧与跨界姿态，核对 20 段骨长、接触误差、转角、连通性、画幅边界、两蹄最短距离及每只蹄实际可见面积。报告异常、修正结果与纹理计划。在我明确确认前停在这里，不绑定纹理、不制作试片。确认后沿用该版号与已确认姿态。

三、确认后绑定持久纹理
为 38 个部件分别建局部贴图，四周预留 48 像素。用固定种子生成略弯的斜切短笔触，固定每笔的位置、笔轴、宽度、色彩和叠印顺序。逐帧逆变换采样，避免重抽纹理和纹理在骨段上滑动。背景与主体用独立样本，匹配颜色、密度、尺度、方向和锐度。
工作画布的每个像素用 4×4 子像素判断最前可见层。外缘和内部重叠都先计算各层覆盖率，窄带平滑权重（本例高斯 σ=2.8 像素），再混合各自独立采样的颜色和剩余背景权重。避免按笔触中心保留整笔造成毛刺，避免整帧模糊。
背景每帧向左 14 像素，承重蹄相对背景每帧移动约 3.69 像素。先从每只蹄的局部图块选亮度和对比度接近背景的区域，本例灰度均值 53±2.2、标准差 43±3。优先选择沿位移方向相隔 4 像素时变化较大的区域。每只蹄只选一次，整个循环固定。换主体或配色时重新测量，不能直接照搬奔狗的背景速度。
先渲染一轮 180 帧试片，分别看承重、收腿、交叉、头颈、鬃尾和暂停接缝。试片只验证动作。完整背景条带长 12600 像素，跨条带笔触也要连续。可以缓存一轮前景及覆盖权重，背景必须独立滚动五轮才闭合。

四、验证与交付
单独确认 BGM 制作方式。选项 1 由 Agent 创作，用户逐首试听确认后再合成。选项 2 由用户自行配乐，Agent 只输出无音轨视频，跳过音乐生成与音频验收。已明确的选项直接沿用。仅试听参考时不必生成音乐。
选择 1 时用 preflight.py --with-audio 检查 FFmpeg 的 aac 编码器。优先听用户指定的参考，比较开头、转折、结尾、音色、低音、重音与留白。不限定电音，不直接使用示例录音。借鉴方形 v5 的经验，对照频段电平调整混音，再试听判断接近程度。奔狗示例以 120 BPM 的短铜管和切分吉他互答，奔马示例把参考约 125 BPM 调为 128 BPM，八小节正好 15 秒，低音闷拨与高八度弹拨交替，第 7.5 秒再加入完整鼓组。按具体动作选择节奏。
先导出与视频等长的独立 WAV，保存在 assets/vN/，按稿编号。提供可播放链接并等待用户逐首确认。方案获批不等于音轨获批。修改后保留旧稿并重新试听。记录选定文件名及 SHA-256，核对后沿用同一版号合成，不重新生成。仅换音乐时复制原视频流，核对哈希。检查音画时长、同步、响度和真峰值，试听编码后首尾接点，并静音复核显形。
输出帧 0 至 899，虚拟帧 900 与首帧逐像素比较，核对速度连续性，禁止在末尾复制首帧。H.264 使用 yuv420p、BT.709、CRF 15，每 180 帧设置关键帧。用 ffprobe 核对规格、音轨和关键帧位置，用 FFmpeg 完整解码。对比末帧到首帧和片内四个同相位接点的普通差分与背景补偿残差。提供片尾一秒接片头一秒的检查片。
并排展示静帧和背景补偿差分。分别统计外缘、内部遮挡和同层相邻像素灰度差，观察细腿与蹄端。排除遮挡，在骨段局部坐标核对跨帧纹理稳定性。记录支撑和摆动的差异。有旧版时同相位对照，说明改进、退步和未验证之处。平均亮度或单项分数不能证明暂停完全隐形。只有解码与抽帧分析时如实说明。交付正片、分镜、对照、验证结果与源码链接。

五、交付可复用的双语技能
中文包 skills/optical-illusion-video/ 用中文正文和中英文描述。纯英文包 skills/optical-illusion-video-en/ 全部使用英文。名称与目录一致，版本 1.0.0，作者 shines77(gz_shines@msn.com)，项目 https://github.com/shines77/optical-illusion-video，MIT。各自提供 SKILL.md、agents/openai.yaml、scripts/、references/、examples/。提供依赖预检、参考片准备、版号查询与预留、循环规划、运动和纹理分析、成片验证。独立测试两包的脚本、相对链接和行为。
原片策略写在每个包的 examples/running-dog.md，依赖预检章节指向它，脚本放在 scripts/ensure_reference.py。两包共用工作区原片，不打包任何视频。首次使用先校验文件大小 10127514 字节和 SHA-256 67f2486f1248f727577ebcd45f1d19619cbff98dfa7b5100064d15db8dd7ca27。有效文件离线复用，保留冲突文件。缺失时按当前提示词语种选站点，简体中文先 Gitee，其他及未知先 GitHub，失败切换另一个站点。下载到临时目录，通过校验才保存。使用以下原始文件地址。
https://github.com/shines77/optical-illusion-video/raw/refs/heads/master/examples/GPT-6.3-Astra-running-dog.mp4
https://gitee.com/shines77/optical-illusion-video/raw/master/examples/GPT-6.3-Astra-running-dog.mp4
同一脚本用 --asset video 默认准备原片，仅在需要配乐或试听参考时用 --asset bgm 获取两首 AAC，--asset all 获取全部。也可按下列标识取单首。将以上 raw 地址末尾的文件名换成对应 AAC 文件名。三份媒体都只存于工作区 examples/，逐项校验、重试、回退，保留同名冲突文件。两首 AAC 署名 shines77，采用 CC BY-SA 4.0。原版 MP4 保留原权利人的全部权利，本项目未另行授权。代码与文档采用 MIT。
dog-bgm → vanishing-dog-square-v1.aac (372529 bytes, SHA-256 7bf7f3e4f011d74339591d0d437144c1579920fc34568a55260870f67d892b13)
gallop-bgm → vanishing-gallop-square-v1.aac (372598 bytes, SHA-256 17d7f75b4d1d684f96968d63e4da72a5c6ec635c72b31e0bae38a8db769121a5)
下载超时排查与实现要求
在本项目的 GitHub 测试中，urllib.request.urlopen 默认发送 Connection: close。服务器已经返回 200，约 90% 的文件已收到，随后读取停滞。只改变这一请求头就能影响复现结果。不要据此推断所有网络的故障原因。排查时记录跳转、响应状态、已收字节数和最长停顿，对同一地址、同一超时设置做对照。
使用 http.client.HTTPSConnection，保留 HTTP/1.1 默认连接行为，读完或失败后主动关闭响应和连接。Python 连接和读取的套接字超时为 60 秒。按首选站、备用站、首选站的顺序共试 3 次，首次校验成功即停止。仅当 3 次都失败时才检查 curl，缺少时通过可用的系统包管理器安装并复检。curl 按原顺序每站试一次，每个请求的连接和总时限都为 60 秒。跳转不单独占用重试次数。两种客户端都只跟随受信任的 HTTPS 跳转，最多 5 次，允许 raw.githubusercontent.com 和 raw.giteeusercontent.com，保留完整查询参数。命中缓存或遇到本地文件冲突时不安装 curl。
提供离线测试和独立联网脚本 tests/test_reference_live.py。用 --count 指定每站每模式的次数，--mode python 走正常流程，curl 模式模拟三次 Python 失败再由真实 curl 下载，both 运行两种模式。每轮用空临时目录，轮换中英文技能，记录各次尝试、客户端、站点、耗时及错误。验证大小、SHA-256、与已有原片逐字节一致和再次调用时的缓存复用，备用站成功单独记录。使用 --asset all --count 1 --mode both 覆盖三个文件、两个站点和两种下载模式，合计 12 轮。
curl 无法安装或全部下载失败时按优先顺序提供两个站点的 /tree/master/examples 目录链接和目标绝对路径。请用户打开目录，点击对应的 MP4 或 AAC，下载该文件并按原名保存，也可从完整仓库复制。继续完成不依赖参考片的工作。
技能应接受任意主体、动作和规格，按需求选运动显形、似动、旋转反转、透视、色彩或图案错觉。按机制设计验收方法。仅在需要关节运动时使用骨架。默认无缝循环，预检所有独立周期。若原速度与时长冲突，给出保持速度的可行时长、保持时长的整轮变速幅度或保留原设置的接缝影响，等用户选择。
在所有语种的 README 和两套技能中写明发布建议，统一使用上面的 1:1、1080x1080 示例。一句话要求不写添加 BGM。视频规格包括发布平台和观看设备。单独列出两种配乐选项，将编曲、混音、画面保真与循环检查写入两套技能的 references/bgm.md。X（Twitter，x.com）、抖音、TikTok、小红书等手机信息流推荐 1:1。X 桌面端的阅读栏宽度也有限，仍推荐方形。主要面向电脑端观看时，如哔哩哔哩（bilibili.com），推荐 16:9 横屏。选择 Agent 配乐时建议搭配欢快、节奏鲜明的 BGM。用户已指定画幅、配乐或静音时遵循其要求。
空请求时展示原片或下载页，依次询问动画效果与要求、视频规格、ImageGen 工具与模型、BGM 制作方式。列出宿主默认项和所有实测可用选项。Codex 默认 gpt-image-2.6 或更高版本，Antigravity 默认 Nano Banana 3 或更高版本，豆包及豆包工作默认 SeeDream 5.0 Pro、SeeDream 5.5 或更高版本。未知平台先探测，区分默认文案与可验证版本。允许自定义模型、MCP、其他技能或无需生图。将开头的一句话要求原样放在回复最后，英文包用英文等义句。收到回答后汇总标题、版号和方案，等确认。已有明确授权时按范围执行，只追问影响结果的缺项。
每个作品保存在 output/{video_title}/。用 README.md 逐版保存可复制的调用提示词、参数、素材来源、命令、验证与局限，同步 output/README.md。成片为 {video_title}-vN.mp4，素材、源码和诊断分别在 assets/vN/、source/vN/、analysis/vN/。版本按已有最高编号递增，续做已确认分镜或配乐时沿用原版号。Git 跟踪索引、说明、每版源码、必要参数和选定分镜，成片、试片和缓存留在本地。示例使用脚本、参数和分镜，在空目录验证可重建。保留已有奔马 v3–v5 和奔狗 v4–v5 的教学差异，不虚构未制作的版本。
```

### English project prompt v2

```text
Act as an optical illusion designer, character animator and video engineer. Complete the demonstration below, then package the workflow as two independent, general-purpose agent skills. The brief must work in a fresh project.

One-line request: Make a 15-second MP4 of a galloping horse in 1:1 at 1080x1080 and 60 fps.

Reveal the horse through motion. In a tracked side view, the horse runs right. Its head, neck, trunk, four legs, mane and tail should read during playback. On pause, each frame should look like a uniform field of red, blue and gold strokes on a dark background. Use ordinary video frames without outlines, shadows, captions or player-state tricks. Prefer procedural rigging and materials. If extra artwork is necessary, use ChatGPT ImageGen and record the verifiable model details.

1. Prepare the environment, reference and revision
Check Python 3.10+, NumPy, OpenCV, FFmpeg, ffprobe and libx264. Reuse a working environment. Attempt to install missing dependencies, isolate new Python packages and recheck. Record the interpreter, dependencies, seed and commands.
Study examples/GPT-6.3-Astra-running-dog.mp4 in the workspace. If missing, apply the reference policy below. Examine stills and adjacent frames. Estimate translation, align the background and compute absolute differences. Measure stride duration, contact velocity and scroll independently. Compare stroke directions, density, gray percentiles and texture autocorrelation half-width at a consistent display size. Distinguish observations from hypotheses about the original rig.
Use output/vanishing-gallop-square/. Check existing source and movies first. Start a new project at v1 or use the next available revision for an existing project. Preserve all earlier versions. Deliver a 1:1, 1080x1080 H.264 MP4 at 60 fps for 15 seconds (900 frames). Use five 180-frame strides and seed 77.
All pose, texture, contact and motion measurements below refer to the working canvas before scaling. Frame the full motion cycle and extend the continuous background above and below. Shift the native foreground down 350 pixels. Take a 1680×1680 viewport starting at x=86, y=0 and scale the composite uniformly to 1080x1080. The 9/14 scale applies to motion too, so the final background travels left 9 pixels per frame. Keep the head, tail and all four hooves in frame throughout the cycle.

2. Deliver the storyboard and wait for approval
Use one pose function for the board and final animation from the first revision. Animate spine lift and pitch, shoulder and hip paths and the phase offset between sides. Give each leg five fixed-length links. Define landing, stance, release and swing. Solve joint angles with weighted damped least squares, then rebuild endpoints with forward kinematics. Lock sole height and angle during stance at ground y=933, moving left about 10.31 px/frame. Allow natural near-extension without flips or abrupt locking. Offset targets smoothly only during swing and solve again. Add progressive delay to eight tail links and seven mane tufts.
Use stable part IDs. Draw tail, far legs, a single torso, mane, head and neck, then near legs. Near legs cover shoulders and hips. Far legs pass behind the torso. Use one local frame for the trunk and partition joint caps by the adjacent segment directions.
Show 12 poses with frame numbers, time, ground, spine, near and far sides and occluded joints. Add a separate layer study. Inspect backswing at F030, crossing at F075, landing at F103 and reach at F158. Audit all 180 poses and the wrap for 20 fixed lengths, contact error, turns, connectivity, cropping, closest hoof spacing and visible area per hoof. Report issues, corrections and the material plan. Stop here for my explicit approval before binding textures or rendering even a trial. Resume the same revision with the approved poses.

3. Bind persistent materials after approval
Give the 38 parts independent local maps with 48 pixels of padding on each side. Seed slightly curved chisel strokes once. Keep position, axis, width, color and paint order stable. Inverse-sample the maps with each bone to prevent sliding or random changes. Match color, density, scale, orientation and sharpness across independently generated foreground and background samples.
Resolve the frontmost owner at 4×4 subpixel positions per pixel of the working canvas. For silhouettes and internal overlaps, smooth coverage weights in a narrow band using Gaussian sigma 2.8 px here. Combine independently sampled colors with the remaining background weight. Reject center-only stroke visibility that leaves protruding tips. Avoid blurring the entire frame.
Scroll left at 14 px/frame. Planted hooves move about 3.69 px/frame relative to the background. In each hoof map, shortlist patches near background luminance and contrast, here gray mean 53 ± 2.2 and standard deviation 43 ± 3. Favor variation across four pixels in the slip direction. Choose once per hoof and lock the offset. Recalculate for other subjects and palettes. The dog’s scroll speed would leave too little slip here.
Preview one 180-frame stride. Inspect stance, recovery, crossings, neck, mane, tail and static seams separately. The trial checks the gait. The seamless background strip spans 12,600 pixels with consistent strokes across its wrap. Cache foreground contributions and coverage for one stride if helpful. Keep the background moving independently for all five strides.

4. Verify and deliver
Ask who will handle the music. In option 1 the agent composes the music and adds it after the user listens and approves each take. In option 2 the user adds music independently. Deliver video without audio and skip music production and audio checks for option 2. Honor existing choices. A request to hear the references alone needs no composition.
For option 1 run preflight.py --with-audio to check FFmpeg's aac encoder. Listen to the user's references first. Compare the opening, transitions, ending, timbre, bass, accents and rests. Do not assume electronic music or reuse demo recordings by default. As in the square v5 scores, use broad spectral levels to guide mixing and compare by ear. The dog example pairs short brass phrases and syncopated guitar at 120 BPM. The horse example adjusts about 125 BPM to 128 for eight bars in 15 seconds, alternating muted and popped octaves before the full kit enters at 7.5 seconds. Choose a groove that suits the animation.
Export separate full-length WAV takes with distinct filenames under assets/vN/. Share playable links and wait for explicit approval of each track. Plan approval does not approve a recording. Keep earlier takes and resubmit changes. Record and verify the approved filename and SHA-256. Use that exact file in the same revision. For music-only changes copy the video stream and verify its hash. Check duration, sync, loudness and true peak. Listen across the encoded join and verify the illusion on mute.
Encode frames 0 through 899. Compare virtual frame 900 to frame zero pixel by pixel and verify velocity across the wrap. Never append a duplicate first frame. Use H.264, yuv420p, BT.709, CRF 15 and a keyframe every 180 frames. Check settings, audio streams and keyframes with ffprobe and decode the full file with FFmpeg. Compare raw and background-compensated changes at the decoded wrap and the four corresponding internal joins. Provide a preview joining the last second to the first.
Show stills next to aligned differences. Measure neighboring gray steps across outer edges, internal occlusions and within layers separately. Inspect thin limbs and hooves. Check temporal texture stability in bone-local coordinates excluding occlusions. Report stance and swing separately. Compare prior revisions at matched phases when available. State gains, regressions and unverified effects. Average brightness alone cannot establish disappearance. Disclose when testing was limited to decoding and frame analysis. Link the movie, board, comparison, verification results and source.

5. Deliver two reusable skills
Use skills/optical-illusion-video/ for Chinese instructions with a bilingual description and skills/optical-illusion-video-en/ for the English-only edition. Match names to directories. Use version 1.0.0, author shines77(gz_shines@msn.com), project https://github.com/shines77/optical-illusion-video and MIT. Include SKILL.md, agents/openai.yaml, scripts/, references/ and examples/ in each pack. Provide preflight, reference setup, revision lookup and reservation, loop planning, motion and texture analysis and movie verification. Test each pack independently for scripts, relative links and behavior.
Link examples/running-dog.md from dependency setup and implement scripts/ensure_reference.py. Both skills share the workspace original. Ship no videos in either skill. On first use verify 10127514 bytes and SHA-256 67f2486f1248f727577ebcd45f1d19619cbff98dfa7b5100064d15db8dd7ca27. Reuse a valid local file offline and preserve conflicts. For a missing file try Gitee first for Simplified Chinese prompts and GitHub first for all other or unknown languages. Fall back to the other host. Validate a temporary download before publishing it. Use these raw endpoints.
https://github.com/shines77/optical-illusion-video/raw/refs/heads/master/examples/GPT-6.3-Astra-running-dog.mp4
https://gitee.com/shines77/optical-illusion-video/raw/master/examples/GPT-6.3-Astra-running-dog.mp4
The same script defaults to --asset video. Use --asset bgm for both AAC demos when composing or previewing and --asset all for all three files. For one track use its ID below. Replace the final filename in each raw URL with the selected filename. Share media only in the workspace examples/ directory. Verify, retry and fall back per file and preserve conflicting files. Credit shines77 for both AAC tracks under CC BY-SA 4.0. The original rights holder reserves all rights to the MP4, with no additional license granted by this project. Code and documentation use MIT.
dog-bgm → vanishing-dog-square-v1.aac (372529 bytes, SHA-256 7bf7f3e4f011d74339591d0d437144c1579920fc34568a55260870f67d892b13)
gallop-bgm → vanishing-gallop-square-v1.aac (372598 bytes, SHA-256 17d7f75b4d1d684f96968d63e4da72a5c6ec635c72b31e0bae38a8db769121a5)
Diagnose stalls before tuning timeouts
In this project's GitHub tests, urllib.request.urlopen sent Connection: close by default. Transfers sometimes stalled after HTTP 200 with roughly 90% of the file received. Changing only this header affected reproducibility on the tested route. Avoid generalizing the cause to other networks. Log redirects, status, bytes received and the longest idle period when investigating. Compare clients on the same URL with the same timeout.
Use http.client.HTTPSConnection with HTTP/1.1 defaults. Close each response and connection after reading or on failure. Set the Python socket timeout to 60 seconds for connections and reads. Make three Python attempts in total, in the order preferred host, alternate host, preferred host. Stop at the first verified file. Only after all three fail, check for curl and install it through an available system package manager if missing, then check again. With curl, try each host once in the original order. Set both connect and total time limits to 60 seconds per request. Redirects do not count as separate attempts. For both clients allow at most five trusted HTTPS redirects, including raw.githubusercontent.com and raw.giteeusercontent.com. Preserve query strings. Skip installation on a cache hit or a local conflict.
Include offline tests and a standalone tests/test_reference_live.py. Use --count per host and mode. Run normal downloads with --mode python, simulate three Python failures before a real curl download with --mode curl, or run both with --mode both. Alternate skill editions in fresh temporary directories. Record attempts, client, host, elapsed time and errors. Verify size, SHA-256, byte equality against the local original when present and cache reuse. Record mirror recovery separately. Run --asset all --count 1 --mode both for 12 trials across three assets, two sites and two modes.
If curl installation or all downloads fail, give both /tree/master/examples directory links in priority order and the absolute destination. Ask the user to open either directory, select the relevant MP4 or AAC file and download it under the same name, or copy it from a full checkout. Continue independent work.
Accept arbitrary subjects, actions and formats. Choose motion camouflage, apparent motion, rotation reversal, perspective, color or pattern illusions as appropriate. Define tests for the chosen mechanism. Rig only articulated subjects. Default to seamless loops. Preflight all independent periods. If duration conflicts with speed, offer feasible durations at the original rate, percentage rate changes for complete cycles at the requested duration and the effect of retaining both settings. Wait for the user's choice.
Include publishing guidance in every README language and both skills, using the 1:1, 1080x1080 example above. Keep music out of the one-line request. Cover the platform and viewing device under video settings. Present the two music choices separately and document arrangement, mixing, video preservation and loop checks in references/bgm.md in both skills. Recommend 1:1 for mobile feeds on X (Twitter, x.com), Douyin, TikTok and Xiaohongshu. Prefer square on desktop X too because its reading column limits the display width. Recommend 16:9 landscape for audiences watching primarily on computers, for example on Bilibili (bilibili.com). For agent-produced tracks, suggest upbeat background music (BGM) with a clear beat. Honor explicit framing, soundtrack or silence requests.
For an empty brief, show the reference or download pages and ask about effect and action, video settings, ImageGen tools and models, and who will handle music. Show host defaults and all discoverable options. Codex defaults to gpt-image-2.6 or later, Antigravity to Nano Banana 3 or later, Doubao and Doubao Work to SeeDream 5.0 Pro, SeeDream 5.5 or later. Probe unknown hosts. Distinguish configured defaults from verified model versions. Allow custom models, MCP, other skills or no image generation. End with the exact one-line example above in the skill's language. After receiving answers, summarize the plan, title and revision and wait for confirmation. Honor prior authorization and ask only about gaps that affect the result.
Use output/{video_title}/. In its README.md record a copyable prompt per revision, settings, asset sources, commands, checks and limitations. Update output/README.md. Save {video_title}-vN.mp4, assets/vN/, source/vN/ and analysis/vN/. Increment the highest existing revision unless resuming an approved storyboard or soundtrack. Track indexes, documentation, each revision's source, required parameters and selected boards in Git. Keep renders, trials and caches local. Ship scripts, parameters and boards as examples and verify a rebuild in an empty folder. Preserve existing horse v3–v5 and dog v4–v5 examples for comparison. Do not invent missing historical revisions.
```

### 第二版复现入口

- [奔马 v5 分层与蹄端取样](../skills/optical-illusion-video/references/gallop-v5.md) · [Galloping horse v5](../skills/optical-illusion-video-en/references/gallop-v5.md)
- [奔狗 v2–v5 的对照与取舍](../skills/optical-illusion-video/references/running-dog.md) · [Running dog v2–v5](../skills/optical-illusion-video-en/references/running-dog.md)
- [示例下载策略](../skills/optical-illusion-video/examples/running-dog.md) · [Reference setup](../skills/optical-illusion-video-en/examples/running-dog.md) · [作品与版本索引](../output/README.md)
- [配乐试听与确认](../skills/optical-illusion-video/references/bgm.md) · [Soundtrack review](../skills/optical-illusion-video-en/references/bgm.md) · [媒体许可](../examples/README.md)
