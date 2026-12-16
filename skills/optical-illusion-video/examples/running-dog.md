# 工作区示例 · 奔狗原片与两首配乐

两套技能共用工作区根目录的 `examples/`。用 Python 3.10+ 运行 [ensure_reference.py](../scripts/ensure_reference.py)。技能包仅附说明与脚本，完整仓库内的三个原文件可离线复用。

两首 AAC 署名 shines77，采用 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)。分享时保留署名、来源及许可链接，注明改动，分享改编作品时遵循相同方式共享条款。MP4 仅作参考，原权利人保留权利，本项目未另行授权。详见[示例媒体许可与署名示例](https://github.com/shines77/optical-illusion-video/tree/master/examples)。

| --asset | 文件名 | 字节 | SHA-256 |
| --- | --- | ---: | --- |
| `video` | `GPT-6.3-Astra-running-dog.mp4` | 10127514 | `67f2486f1248f727577ebcd45f1d19619cbff98dfa7b5100064d15db8dd7ca27` |
| `dog-bgm` | `vanishing-dog-square-v1.aac` | 372529 | `7bf7f3e4f011d74339591d0d437144c1579920fc34568a55260870f67d892b13` |
| `gallop-bgm` | `vanishing-gallop-square-v1.aac` | 372598 | `17d7f75b4d1d684f96968d63e4da72a5c6ec635c72b31e0bae38a8db769121a5` |

不指定 `--asset` 等同于 `video`。按需选一份素材，或使用 `bgm` 获取两首配乐、`all` 获取全部三份。每个文件独立校验、重试和回退。组命令返回按素材标识分组的 JSON，遇到冲突会继续处理其他文件。任一项返回 `manual` 时退出码为 1，检查各项结果。

1. 根据用户当前提示词判断语种。简体中文设 `$language` 为 `zh-Hans`，先 Gitee 后 GitHub。其他语种含繁体中文和无法判断的情况均设为 `en`，先 GitHub 后 Gitee。不要根据技能包语言判断。
2. 执行下方命令。校验匹配时离线复用。文件缺失时使用对应站点的原始文件地址下载到临时目录，校验大小和 SHA-256 后才写入目标位置。网络错误、网页内容、截断或摘要不符都会触发备用站点。已有同名文件若校验不符，保留文件并告知冲突。
3. 返回 `manual` 或无法自动下载时，用用户的语言按优先顺序给出两个目录链接和目标绝对路径，提示用户手动下载对应的 MP4 或 AAC，必要时新建 examples 目录并将文件保存到指定位置。若网页不可用，也可从完整仓库复制素材。分析前重新校验，其他不依赖素材的工作可以继续。

## 自动下载（raw）

1. Python 一共尝试 3 次，顺序为首选站、备用站、首选站。任一次下载通过校验就停止。使用 `http.client.HTTPSConnection` 的 HTTP/1.1 默认连接行为，套接字超时 60 秒，读取结束后关闭连接。重定向计入同一次尝试。
2. 仅在这 3 次全部失败后检测 curl。缺少时尝试通过系统包管理器安装并复检。curl 按原优先顺序依次尝试两站，每站一次，每个 HTTP 请求的连接超时和总时限均为 60 秒。安装失败或两站均失败时，提供下方的手动下载指引。
3. 两种客户端均最多跟随 5 次 HTTPS 跳转，支持 GitHub 的 `raw.githubusercontent.com` 和 Gitee 的 `raw.giteeusercontent.com`，保留查询参数。先核对临时文件大小及 SHA-256，再保存素材。命中缓存或本地文件冲突时跳过下载和安装。

返回值中的 `attempts` 按顺序列出每次尝试。下载成功时，`method` 和 `source` 标明最终使用的客户端和站点。分站测试时，备用站下载成功只计为回退。

- `GPT-6.3-Astra-running-dog.mp4` · [GitHub](https://github.com/shines77/optical-illusion-video/raw/refs/heads/master/examples/GPT-6.3-Astra-running-dog.mp4) · [Gitee](https://gitee.com/shines77/optical-illusion-video/raw/master/examples/GPT-6.3-Astra-running-dog.mp4)
- `vanishing-dog-square-v1.aac` · [GitHub](https://github.com/shines77/optical-illusion-video/raw/refs/heads/master/examples/vanishing-dog-square-v1.aac) · [Gitee](https://gitee.com/shines77/optical-illusion-video/raw/master/examples/vanishing-dog-square-v1.aac)
- `vanishing-gallop-square-v1.aac` · [GitHub](https://github.com/shines77/optical-illusion-video/raw/refs/heads/master/examples/vanishing-gallop-square-v1.aac) · [Gitee](https://gitee.com/shines77/optical-illusion-video/raw/master/examples/vanishing-gallop-square-v1.aac)

## 从 examples 目录手动下载

打开下方任一仓库的 `examples/` 目录，按返回的文件名点开 MP4 或 AAC，在文件页面下载，保留原文件名并保存到工作区根目录的 `examples/` 下。

[GitHub](https://github.com/shines77/optical-illusion-video/tree/master/examples) · [Gitee](https://gitee.com/shines77/optical-illusion-video/tree/master/examples)

## 在工作区根目录执行

```powershell
$ref = & $py -B "$skill/scripts/ensure_reference.py" --language $language --workspace (Get-Location).Path | ConvertFrom-Json
$ref
```

需要配乐时任选下方一条命令，也可指定 `dog-bgm` 或 `gallop-bgm`。试听方法见[配乐制作与验收](../references/bgm.md)。

```powershell
& $py -B "$skill/scripts/ensure_reference.py" --language $language --asset bgm
& $py -B "$skill/scripts/ensure_reference.py" --language $language --asset all
```
