# 原版《奔跑的狗》首次使用说明

两套技能共用用户项目根目录下的 `examples/GPT-6.3-Astra-running-dog.mp4`。在该根目录用 Python 3.10+ 运行 [ensure_reference.py](../scripts/ensure_reference.py)。

1. 根据用户当前提示词判断语种。简体中文设 `$language` 为 `zh-Hans`，先 Gitee 后 GitHub。其他语种含繁体中文和无法判断的情况均设为 `en`，先 GitHub 后 Gitee。不要根据技能包语言判断。
2. 执行下方命令。校验匹配时离线复用。文件缺失时使用对应站点的原始文件地址下载到临时目录，校验大小和 SHA-256 后才写入目标位置。网络错误、网页内容、截断或摘要不符都会触发备用站点。已有同名文件若校验不符，保留文件并告知冲突。
3. 返回 `manual` 或无法自动下载时，用用户的语言按优先顺序给出两个目录链接和目标绝对路径，提示用户手动下载原版 MP4，必要时新建 examples 目录并将文件保存到指定位置。若网页不可用，也可从完整仓库复制原片。分析前重新校验，其他不依赖原片的工作可以继续。

## 自动下载（raw）

脚本使用 Python 标准库 `http.client.HTTPSConnection`，套接字超时为 25 秒。最多跟随 5 次 HTTPS 跳转，支持 GitHub 的 `raw.githubusercontent.com` 和 Gitee 的 `raw.giteeusercontent.com`。保留查询参数，使用 HTTP/1.1 默认连接行为，读取结束后关闭连接。联网测试时使用空工作区，核对 `source` 是目标站点且 `errors` 为空。

[GitHub](https://github.com/shines77/optical-illusion-video/raw/refs/heads/master/examples/GPT-6.3-Astra-running-dog.mp4) · [Gitee](https://gitee.com/shines77/optical-illusion-video/raw/master/examples/GPT-6.3-Astra-running-dog.mp4)

## 从 examples 目录手动下载

打开下方任一仓库的 `examples/` 目录，点击 `GPT-6.3-Astra-running-dog.mp4`，在文件页面下载原片，保留原文件名并保存到工作区根目录的 `examples/` 下。

[GitHub](https://github.com/shines77/optical-illusion-video/tree/master/examples) · [Gitee](https://gitee.com/shines77/optical-illusion-video/tree/master/examples)

## 在工作区根目录执行

```powershell
$ref = & $py -B "$skill/scripts/ensure_reference.py" --language $language --workspace (Get-Location).Path | ConvertFrom-Json
$ref
```

10,127,514 bytes · SHA-256 `67f2486f1248f727577ebcd45f1d19619cbff98dfa7b5100064d15db8dd7ca27`
