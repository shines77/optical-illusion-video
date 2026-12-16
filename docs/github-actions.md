# 用 GitHub Actions 运行离线检查

下面是可选配置。仓库中的本页只展示做法，不会触发工作流。先在仓库根目录运行与 CI 相同的命令。

```sh
python -B -m unittest discover -s tests -p "test_*.py" -v
```

需要 Python 3.10+、Git 和完整检出，包括根目录的 `examples/`。测试只用 Python 标准库。它们检查下载与回退、预检行为、两套技能的一致性、语言导航、徽章以及文档中的本地文件链接。联网下载测试只在直接运行对应脚本时执行。离线测试不安装视频工具，也不渲染视频。

## 添加工作流

1. 在仓库根目录创建 `.github/workflows/checks.yml`，复制下方 YAML。也可通过 GitHub 的 **Add file → Create new file** 输入同一路径。只使用其中一种方式。
2. 自行提交并推送该文件到 `master`。若仓库禁用了 Actions，先在 **Settings → Actions → General** 检查仓库策略是否允许这两个官方操作。
3. 打开 **Actions → Offline checks**，选择一次运行，查看各平台的 **Run offline tests** 日志。工作流进入默认分支后，也可以点击 **Run workflow** 手动运行。

```yaml
name: Offline checks

on:
  push:
    branches: [master]
  pull_request:
    branches: [master]
  workflow_dispatch:

permissions:
  contents: read

jobs:
  tests:
    strategy:
      fail-fast: false
      matrix:
        include:
          - os: ubuntu-latest
            python: "3.10"
          - os: windows-latest
            python: "3.14"
    runs-on: ${{ matrix.os }}
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@v7
        with:
          persist-credentials: false
      - uses: actions/setup-python@v7
        with:
          python-version: ${{ matrix.python }}
      - name: Run offline tests
        run: python -B -m unittest discover -s tests -p "test_*.py" -v
```

配置只读取仓库，无需自定义密钥，也没有打标签、打包或发布步骤。安装 Python 和检出仓库需要联网。若默认分支改名，同步调整两个 `branches` 条件。

## 发布前的本地补充检查

如已安装视频依赖，在仓库根目录用 PowerShell 复核 AAC 编码器和两套技能的缓存。最后一条命令对两个站点进行真实下载，需要联网和 curl。

```powershell
foreach ($name in 'optical-illusion-video', 'optical-illusion-video-en') {
    $s = "skills/$name/scripts"
    python -B "$s/preflight.py" --check-only --with-audio
    if ($LASTEXITCODE) { throw "Preflight failed" }
    python -B "$s/ensure_reference.py" --language zh-Hans --asset all
    if ($LASTEXITCODE) { throw "Reference check failed" }
}
python -B tests/test_reference_live.py --asset all --count 1 --mode both
```

GitHub 官方资料：[快速入门](https://docs.github.com/en/actions/get-started/quickstart) · [检出仓库](https://github.com/actions/checkout) · [准备 Python](https://github.com/actions/setup-python) · [手动运行工作流](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow)
