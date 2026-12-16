# 项目协作约定

## 基本要求

- 你是一名资深视觉错觉专家
- 遇到不确定的地方先问我
- 为了减少对上下文的污染，所有的文档在 `AGENTS.md` 中只保存文档的引用和简单介绍，便于索引和按需加载

## 项目设定

- `optical-illusion-video` 按动画需求、视频规格、生图偏好与配乐方式制作视错觉视频。代码与文档采用 [MIT](LICENSE)，两首 AAC 采用 CC BY-SA 4.0，参考 MP4 由原权利人保留权利。见[示例媒体许可](examples/README.md)。
- 区分技能发布版本（如 `1.0.0`）和作品迭代编号（如 `v1`）。用户明确要求审核分镜时，等其确认再绑定纹理和渲染。

## 架构设计与项目目录

- [中文技能](skills/optical-illusion-video/SKILL.md) 与 [纯英文技能](skills/optical-illusion-video-en/SKILL.md) 可独立使用。同步维护元数据、入口、脚本和示例，英文包内的说明和提示使用英文。
- 工作区 [examples](examples/) 统一存放[奔狗原片](examples/GPT-6.3-Astra-running-dog.mp4)、[奔狗配乐](examples/vanishing-dog-square-v1.aac)和[奔马配乐](examples/vanishing-gallop-square-v1.aac)。[中文下载策略](skills/optical-illusion-video/examples/running-dog.md)与[英文下载策略](skills/optical-illusion-video-en/examples/running-dog.md)共用根目录文件，技能包不附媒体。
- [作品与版本索引](output/README.md) 记录归档规则。每次迭代同步索引与作品 README 的调用提示词、复现命令和状态，保留历史版本。
- 按 [.gitignore](.gitignore) 提交每版源码、必要参数和选定分镜。成片、试片、可重建素材与一般诊断仅保留在本地。

## 项目命令

在仓库根目录运行，英文包可替换技能目录。需要安装缺失依赖时去掉 `--check-only`，后续用预检返回的 Python 解释器。

```powershell
$s = 'skills/optical-illusion-video/scripts'
python -B "$s/preflight.py" --check-only
python -B "$s/preflight.py" --check-only --with-audio
python -B -m unittest discover -s tests -p "test_*.py"
python -B "$s/ensure_reference.py" --language zh-Hans --asset all
python -B "$s/version.py" vanishing-dog
python -B "$s/plan_loop.py" --seconds 15 --fps 60 --period 168.8
```

- [示例离线测试](tests/test_reference.py) 覆盖两包一致性、60 秒超时、两站跳转、MP4 与 AAC 校验复用及冲突保护、3 次 Python 失败后按需安装 curl 和手动下载入口。
- [配乐预检测试](tests/test_preflight.py)与[发布检查](tests/test_release.py)覆盖可选 AAC 编码、双语包一致性、首页与本地链接。参见 [GitHub Actions 配置方法](docs/github-actions.md)。
- [示例联网测试](tests/test_reference_live.py) 默认只测 MP4，增加 `--asset bgm` 测两首 AAC，`--asset all` 测三份素材。单独运行 `python -B tests/test_reference_live.py --count 2 --mode both`。每份素材每站每模式各测 2 次，合计 8 轮。默认每站 4 次，`python` 走正常流程，`curl` 模拟 3 次 Python 失败后真实下载，`both` 两项都跑。模拟兜底需已有 curl。跨站回退不计为首选站成功。
- 预留版本、分析参考片、检查成片的命令见 [技能主流程](skills/optical-illusion-video/SKILL.md)。区分规格检查、逐帧分析与实际观看结果。

## 项目文档

详细说明按需放入 `docs/`，此处保留索引和简短介绍。

- [简体中文首页](README.md) 和 [英文首页](README.en.md) 随日常变更同步更新。其余十种语言在阶段性定稿时统一更新。每页保留标题下的徽章、语言栏和项目仓库链接，当前语言不加链接。
- [配乐制作与验收](skills/optical-illusion-video/references/bgm.md)要求 Agent 先交付独立音频，等用户逐首试听确认后，核对所选 WAV 的 SHA-256，沿用当前版号合成。
- [更新日志](CHANGELOG.md)与 1.0.0 [中文发布说明](docs/RELEASE_NOTES-1.0.0.md)、[英文发布说明](docs/RELEASE_NOTES-1.0.0.en.md)按技能版本维护。
- [局部纹理绑定](skills/optical-illusion-video/references/skeletal-animation.md)、[定长骨骼及接地检查](skills/optical-illusion-video/references/gallop-v4.md) 与 [奔马 v5 分层和蹄端取样](skills/optical-illusion-video/references/gallop-v5.md) 说明奔马示例和复现方法。
- [奔狗 v2–v5](skills/optical-illusion-video/references/running-dog.md) 说明分层贴图、斜切笔触、承重与静帧检查，附 v4 和 v5 重建命令。默认无缝循环，时长与速度冲突时按技能流程先确认取舍。
- [原始需求](docs/project-prompt.md) 与 [提示词历史](docs/prompt-logs.md) 供按需追溯，历史名称和路径保持原样。
- [反推提示词首版](docs/reverse-prompt.md) 保留奔马 v4 方案。[第二版](docs/reverse-prompt.md#v2) 汇总奔马与奔狗 v5 的分层贴图、接地取样、循环验收、配乐试听和双语技能交付要求。

## 沟通规则

- 默认响应语言：简体中文
- 交互协议：全程使用简体中文同用户沟通或汇报，提供简洁有力的进展总结

## Git 约定

- 使用 Git 管理仓库，提交信息遵循 Conventional Commits
- 每个有意义的阶段性变更都要单独提交，不堆成一个大提交
- 提交信息主体使用中文，格式：`前缀: [模块]变更的内容`，前缀如 `feat`、`fix`、`refactor`、`docs`、`test`、`build`、`chore` 保持常规英文短词
- 首行简要描述核心变更；空行后补充中文详细说明，必要时用项目符号列出实现细节、原因和验证结果
- 编辑前和提交前检查 `git status` 与相关 diff；只暂存本阶段文件，不使用 `git add .` 或 `git add -A` 混入无关文件
- 不覆盖、重置、清理或丢弃用户已有的无关修改；禁止使用 `git reset --hard`、`git clean` 等破坏性命令
- 除非用户要求，永远不要主动 push，让用户自己手动 push
