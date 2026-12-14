# Optical Illusion Video

[![Release](https://img.shields.io/github/v/release/shines77/optical-illusion-videos-releases?label=release&color=111111)](https://github.com/shines77/optical-illusion-videos-releases/releases/latest) [![Stars](https://img.shields.io/github/stars/shines77/optical-illusion-videos?style=flat&color=111111)](https://github.com/shines77/optical-illusion-videos/stargazers)  [![License](https://img.shields.io/badge/license-MIT-111111)](LICENSE)<br>

| [简体中文](README.md) | 繁體中文 | [English](README.en.md) | [Français](README.fr.md) | [Español](README.es.md) | [Deutsch](README.de.md) | [Русский](README.ru.md) | [Ελληνικά](README.el.md) | [العربية](README.ar.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Tiếng Việt](README.vi.md) |

**播放時看得見奔跑的狗，暫停時牠就消失了。** Optical Illusion Video 是供 AI 代理使用的視錯覺影片製作技能，可製作運動顯形、似動、旋轉反轉、透視、色彩與圖案錯覺。中英文版皆為 `1.0.0`。

**[播放原版《奔跑的狗》，試著暫停影片](skills/optical-illusion-video/examples/running-dog.mp4)**

在我們重現的效果中，狗身上的彩色筆觸隨骨骼移動，背景筆觸則往左移。兩層的色彩、大小與密度分布相近。播放時，共同移動的筆觸勾勒出狗的輪廓，暫停後這項線索隨之消失。

## 快速開始

[简体中文 · optical-illusion-video](skills/optical-illusion-video/SKILL.md) · [English · optical-illusion-video-en](skills/optical-illusion-video-en/SKILL.md)

選擇一個語言套件。可讓代理直接讀取對應的 `SKILL.md`，或將整個技能目錄複製到平台的技能資料夾，例如 Codex 的 `~/.codex/skills/`。請保留腳本、參考資料與範例。

也可以直接請 Agent 安裝。

```text
請幫我安裝 https://github.com/shines77/optical-illusion-video/tree/master/skills/optical-illusion-video 這個 skill 到目前的儲存庫或工作區。
```

在支援技能的對話中輸入以下要求。

```text
$optical-illusion-video
幫我製作一支 16:9、1080p、每秒 60 格、長度 15 秒的 MP4 影片，主角是一匹奔跑的馬。
```

也可以只輸入技能名稱。代理會詢問**動畫效果與需求、影片規格、生圖工具與模型**，展示參考影片和選項，再確認作品名稱與版本。可指定 MCP、其他技能或不生圖。想先看動作，可加上「請先提供骨骼分鏡，等我確認再算圖」。

## 從骨骼分鏡到成片

奔馬 v3 將筆觸固定在各骨段的區域座標中。v4 增加固定骨長、反向運動學與馬蹄著地限制。下圖由實際算圖用的姿勢函式產生。青綠與橘色代表近側與遠側，白色代表脊柱與尾巴。檢查分鏡和完整週期後，再綁定紋理、製作測試片並驗證成片。

[v3 骨骼與局部紋理](skills/optical-illusion-video/references/skeletal-animation.md) · [v4 骨骼分鏡與馬蹄著地](skills/optical-illusion-video/references/gallop-v4.md)

![v4 骨骼分鏡與馬蹄著地](skills/optical-illusion-video/examples/vanishing-gallop-v4/rig-board.png)

製作需要 Python 3.10+、NumPy、OpenCV、FFmpeg、ffprobe 與 libx264。在專案根目錄執行下列指令可檢查相依套件與下一版號，不會寫入檔案。移除 `--check-only` 後會嘗試安裝缺少的套件。

```sh
python -B skills/optical-illusion-video/scripts/preflight.py --check-only
python -B skills/optical-illusion-video/scripts/version.py vanishing-dog
```

## 輸出與版本管理

每個作品存放在 `output/{video_title}/`。素材、可重複執行的腳本、測試片與診斷結果依 `v1`、`v2` 等版本分開保存。以下是本機輸出範例，成片與製作歷程不隨儲存庫發佈。

```text
output/vanishing-dog/
├── assets/v1/
├── source/v1/
├── analysis/v1/
└── vanishing-dog-v1.mp4
```

## 專案儲存庫

- `GitHub`：[https://github.com/shines77/optical-illusion-video](https://github.com/shines77/optical-illusion-video)
- `Gitee` ：[https://gitee.com/shines77/optical-illusion-video](https://gitee.com/shines77/optical-illusion-video)

## 授權條款

本專案採用 [MIT 授權條款](LICENSE)。作者為 [shines77](mailto:gz_shines@msn.com)。
