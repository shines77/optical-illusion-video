# Original running dog · first use

Keep one copy at `examples/GPT-6.3-Astra-running-dog.mp4` under the user's workspace root. Both skills share this file. Run [ensure_reference.py](../scripts/ensure_reference.py) from that root with Python 3.10+.

1. Infer language from the current user prompt. Set `$language` to `zh-Hans` for Simplified Chinese (Gitee first, then GitHub). Use `en` for every other language, including Traditional Chinese, or if uncertain (GitHub first, then Gitee). The installed skill language is independent of this choice.
2. Run the command below. A matching file is reused offline. For a missing file, the script requests raw bytes from the corresponding host, validates size and SHA-256 in a temporary directory, then publishes the file. A network error, HTML response, partial file or wrong hash triggers the second host. Preserve a conflicting local file and explain the conflict.
3. On `manual` or when downloads are unavailable, give both directory links in priority order and the absolute destination in the user's language. Ask the user to download the original MP4 from either page, create the examples directory if needed and save the file at the specified path. If a page is unavailable, they can also copy the original from a full checkout. Recheck before analysis. Continue work that does not require the clip.

## Automatic download (raw)

The script uses Python’s `http.client.HTTPSConnection` with a 25-second socket timeout. It follows up to five HTTPS redirects, including GitHub’s `raw.githubusercontent.com` and Gitee’s `raw.giteeusercontent.com`. Keep query parameters intact and let HTTP/1.1 manage the connection until the response has been read. For a live check, use an empty workspace and verify that `source` is the intended host and `errors` is empty.

[GitHub](https://github.com/shines77/optical-illusion-video/raw/refs/heads/master/examples/GPT-6.3-Astra-running-dog.mp4) · [Gitee](https://gitee.com/shines77/optical-illusion-video/raw/master/examples/GPT-6.3-Astra-running-dog.mp4)

## Manual download from the examples directory

Open either repository’s `examples/` directory below. Select `GPT-6.3-Astra-running-dog.mp4`, download the original file and save it under the same name in the workspace’s `examples/` directory.

[GitHub](https://github.com/shines77/optical-illusion-video/tree/master/examples) · [Gitee](https://gitee.com/shines77/optical-illusion-video/tree/master/examples)

## Run from the workspace root

```powershell
$ref = & $py -B "$skill/scripts/ensure_reference.py" --language $language --workspace (Get-Location).Path | ConvertFrom-Json
$ref
```

10,127,514 bytes · SHA-256 `67f2486f1248f727577ebcd45f1d19619cbff98dfa7b5100064d15db8dd7ca27`
