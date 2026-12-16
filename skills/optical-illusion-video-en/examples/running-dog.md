# Workspace examples · running dog video and two soundtrack demos

Both skills share the workspace’s `examples/` directory. Run [ensure_reference.py](../scripts/ensure_reference.py) with Python 3.10+. Each skill ships instructions and scripts only. A full checkout provides all three files offline.

The two AAC demos are credited to shines77 under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Preserve the credit, source and license link, state changes and follow ShareAlike when distributing adaptations. The MP4 is for reference only. Its original rights holder reserves all rights and the project grants no additional license. See [media terms and credit examples](https://github.com/shines77/optical-illusion-video/tree/master/examples).

| --asset | Filename | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| `video` | `GPT-6.3-Astra-running-dog.mp4` | 10127514 | `67f2486f1248f727577ebcd45f1d19619cbff98dfa7b5100064d15db8dd7ca27` |
| `dog-bgm` | `vanishing-dog-square-v1.aac` | 372529 | `7bf7f3e4f011d74339591d0d437144c1579920fc34568a55260870f67d892b13` |
| `gallop-bgm` | `vanishing-gallop-square-v1.aac` | 372598 | `17d7f75b4d1d684f96968d63e4da72a5c6ec635c72b31e0bae38a8db769121a5` |

Omitting `--asset` selects `video`. Choose a single asset, `bgm` for both tracks or `all` for all three files. Each file has independent verification, retries and fallback. Group commands return JSON keyed by asset ID and continue after local conflicts. Check each result. Any `manual` result sets exit code 1.

1. Infer language from the current user prompt. Set `$language` to `zh-Hans` for Simplified Chinese (Gitee first, then GitHub). Use `en` for every other language, including Traditional Chinese, or if uncertain (GitHub first, then Gitee). The installed skill language is independent of this choice.
2. Run the command below. A matching file is reused offline. For a missing file, the script requests raw bytes from the corresponding host, validates size and SHA-256 in a temporary directory, then publishes the file. A network error, HTML response, partial file or wrong hash triggers the second host. Preserve a conflicting local file and explain the conflict.
3. On `manual` or when downloads are unavailable, give both directory links in priority order and the absolute destination in the user's language. Ask the user to download the requested MP4 or AAC from either page, create the examples directory if needed and save the file at the specified path. If a page is unavailable, they can also copy the file from a full checkout. Recheck before analysis. Continue work that does not require this file.

## Automatic download (raw)

1. Try Python three times in total, in the order preferred host, alternate host, preferred host. Stop on the first verified download. Use `http.client.HTTPSConnection` with the HTTP/1.1 defaults and a 60-second socket timeout. Close the connection after reading. A redirect is part of the same attempt.
2. Only after all three attempts fail, look for curl. If missing, try installing it with the system package manager and check again. Use curl once per host in the original order. Its connection and total time limits are 60 seconds per HTTP request. If installation or both transfers fail, give the manual instructions below.
3. Both clients allow up to five HTTPS redirects, including GitHub’s `raw.githubusercontent.com` and Gitee’s `raw.giteeusercontent.com`. Preserve query parameters. Check the temporary file’s size and SHA-256 before publishing it. A valid cache or a local conflict skips all downloads and installation.

The result lists the route in `attempts`. For a download, `method` and `source` identify the successful client and repository. A recovery from the alternate host counts as a fallback in site-specific tests.

- `GPT-6.3-Astra-running-dog.mp4` · [GitHub](https://github.com/shines77/optical-illusion-video/raw/refs/heads/master/examples/GPT-6.3-Astra-running-dog.mp4) · [Gitee](https://gitee.com/shines77/optical-illusion-video/raw/master/examples/GPT-6.3-Astra-running-dog.mp4)
- `vanishing-dog-square-v1.aac` · [GitHub](https://github.com/shines77/optical-illusion-video/raw/refs/heads/master/examples/vanishing-dog-square-v1.aac) · [Gitee](https://gitee.com/shines77/optical-illusion-video/raw/master/examples/vanishing-dog-square-v1.aac)
- `vanishing-gallop-square-v1.aac` · [GitHub](https://github.com/shines77/optical-illusion-video/raw/refs/heads/master/examples/vanishing-gallop-square-v1.aac) · [Gitee](https://gitee.com/shines77/optical-illusion-video/raw/master/examples/vanishing-gallop-square-v1.aac)

## Manual download from the examples directory

Open either repository’s `examples/` directory below. Select the MP4 or AAC named in the result, download the original file and save it under the same name in the workspace’s `examples/` directory.

[GitHub](https://github.com/shines77/optical-illusion-video/tree/master/examples) · [Gitee](https://gitee.com/shines77/optical-illusion-video/tree/master/examples)

## Run from the workspace root

```powershell
$ref = & $py -B "$skill/scripts/ensure_reference.py" --language $language --workspace (Get-Location).Path | ConvertFrom-Json
$ref
```

For music, choose one command below or specify `dog-bgm` or `gallop-bgm`. See [soundtrack production and checks](../references/bgm.md) for listening notes.

```powershell
& $py -B "$skill/scripts/ensure_reference.py" --language $language --asset bgm
& $py -B "$skill/scripts/ensure_reference.py" --language $language --asset all
```
