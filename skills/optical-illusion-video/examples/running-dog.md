# 原版《奔跑的狗》首次使用说明

两套技能共用用户项目根目录下的 `examples/GPT-6.3-Astra-running-dog.mp4`。在该根目录用 Python 3.10+ 运行 [ensure_reference.py](../scripts/ensure_reference.py)。

1. 根据用户当前提示词判断语种。简体中文设 `$language` 为 `zh-Hans`，先 Gitee 后 GitHub。其他语种含繁体中文和无法判断的情况均设为 `en`，先 GitHub 后 Gitee。不要根据技能包语言判断。
2. 执行下方命令。校验匹配时离线复用。文件缺失时使用对应站点的原始文件地址下载到临时目录，校验大小和 SHA-256 后才写入目标位置。网络错误、网页内容、截断或摘要不符都会触发备用站点。已有同名文件若校验不符，保留文件并告知冲突。
3. 返回 `manual` 或无法自动下载时，用用户的语言按优先顺序给出两个页面和目标绝对路径，提示用户手动下载原版 MP4，必要时新建 examples 目录并将文件保存到指定位置。若网页不可用，也可从完整仓库复制原片。分析前重新校验，其他不依赖原片的工作可以继续。

## 自动下载（raw）

[GitHub](https://github.com/shines77/optical-illusion-video/raw/refs/heads/master/examples/GPT-6.3-Astra-running-dog.mp4) · [Gitee](https://gitee.com/shines77/optical-illusion-video/raw/master/examples/GPT-6.3-Astra-running-dog.mp4)

## 手动下载（blob）

脚本使用匿名请求。仓库为私有时，请在浏览器中用有读取权限的账号登录后打开文件页面，或从已获授权的完整仓库复制原片。不要在链接中填写凭据。

[GitHub](https://github.com/shines77/optical-illusion-video/blob/master/examples/GPT-6.3-Astra-running-dog.mp4) · [Gitee](https://gitee.com/shines77/optical-illusion-video/blob/master/examples/GPT-6.3-Astra-running-dog.mp4)

## 在工作区根目录执行

```powershell
$ref = & $py -B "$skill/scripts/ensure_reference.py" --language $language --workspace (Get-Location).Path | ConvertFrom-Json
$ref
```

10,127,514 bytes · SHA-256 `67f2486f1248f727577ebcd45f1d19619cbff98dfa7b5100064d15db8dd7ca27`
