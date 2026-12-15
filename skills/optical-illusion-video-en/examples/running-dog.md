# Original running dog · first use

Keep one copy at `examples/GPT-6.3-Astra-running-dog.mp4` under the user's workspace root. Both skills share this file. Run [ensure_reference.py](../scripts/ensure_reference.py) from that root with Python 3.10+.

1. Infer language from the current user prompt. Set `$language` to `zh-Hans` for Simplified Chinese (Gitee first, then GitHub). Use `en` for every other language, including Traditional Chinese, or if uncertain (GitHub first, then Gitee). The installed skill language is independent of this choice.
2. Run the command below. A matching file is reused offline. For a missing file, the script requests raw bytes from the corresponding host, validates size and SHA-256 in a temporary directory, then publishes the file. A network error, HTML response, partial file or wrong hash triggers the second host. Preserve a conflicting local file and explain the conflict.
3. On `manual` or when downloads are unavailable, give both links in priority order and the absolute destination in the user's language. Ask the user to download the original MP4 from either page, create the examples directory if needed and save the file at the specified path. If a page is unavailable, they can also copy the original from a full checkout. Recheck before analysis. Continue work that does not require the clip.

Original file pages for manual download

[GitHub](https://github.com/shines77/optical-illusion-video/tree/master/examples/GPT-6.3-Astra-running-dog.mp4) · [Gitee](https://gitee.com/shines77/optical-illusion-video/tree/master/examples/GPT-6.3-Astra-running-dog.mp4)

```powershell
$ref = & $py -B "$skill/scripts/ensure_reference.py" --language $language --workspace (Get-Location).Path | ConvertFrom-Json
$ref
```

10,127,514 bytes · SHA-256 `67f2486f1248f727577ebcd45f1d19619cbff98dfa7b5100064d15db8dd7ca27`
