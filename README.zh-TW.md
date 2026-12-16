# Optical Illusion Video

[![Release](https://img.shields.io/github/v/release/shines77/optical-illusion-video?label=release&color=111111)](https://github.com/shines77/optical-illusion-video/releases/latest) [![Stars](https://img.shields.io/github/stars/shines77/optical-illusion-video?style=flat&color=111111)](https://github.com/shines77/optical-illusion-video/stargazers)  [![License](https://img.shields.io/badge/license-MIT-111111)](LICENSE)<br>

| [简体中文](README.md) | 繁體中文 | [English](README.en.md) | [Français](README.fr.md) | [Español](README.es.md) | [Deutsch](README.de.md) | [Русский](README.ru.md) | [Ελληνικά](README.el.md) | [العربية](README.ar.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Tiếng Việt](README.vi.md) |

**播放時看得見奔跑的狗，暫停時牠就消失了。** Optical Illusion Video 是供 AI 代理使用的視錯覺影片製作技能，可製作運動顯形、似動、旋轉反轉、透視、色彩與圖案錯覺。中英文版皆為 `1.0.0`。

**[播放原版《奔跑的狗》，試著暫停影片](examples/GPT-6.3-Astra-running-dog.mp4)**

在我們重現的效果中，狗身上的彩色筆觸隨骨骼移動，背景筆觸則往左移。兩層的色彩、大小與密度分布相近。播放時，共同移動的筆觸勾勒出狗的輪廓，暫停後這項線索隨之消失。

## 快速開始

[简体中文 · optical-illusion-video](skills/optical-illusion-video/SKILL.md) · [English · optical-illusion-video-en](skills/optical-illusion-video-en/SKILL.md)

選擇一個語言套件。可讓代理直接讀取對應的 `SKILL.md`，或將整個技能目錄複製到平台的技能資料夾，例如 Codex 的 `~/.codex/skills/`。請保留腳本、參考資料與範例。

兩套技能共用工作區 `examples/` 內的[原始參考影片](skills/optical-illusion-video/examples/running-dog.md)。首次使用會核對檔案大小與 SHA-256。完整的儲存庫可離線使用原片。缺少檔案時，簡體中文請求先試 Gitee，其餘語言或無法判斷時先試 GitHub。腳本匿名下載 raw 檔案，失敗就換站。Python 共嘗試下載 3 次。若 3 次都失敗，腳本才會檢查是否已安裝 curl，必要時嘗試安裝，再用 curl 依原順序向兩個網站重試。若仍無法下載，代理會提供兩個儲存庫的 `examples/` 目錄連結與儲存路徑。開啟任一目錄，點選 `GPT-6.3-Astra-running-dog.mp4` 即可前往檔案頁面下載。

也可以直接請 Agent 安裝。

```text
請幫我安裝 https://github.com/shines77/optical-illusion-video/tree/master/skills/optical-illusion-video 這個 skill 到目前的儲存庫或工作區。
```

在支援技能的對話中輸入以下要求。

```text
$optical-illusion-video
幫我製作一支寬高比 1:1、解析度 1080x1080、每秒 60 格、長度 15 秒的 MP4 影片，主角是一匹奔跑的馬。
```

也可以只輸入技能名稱。代理會詢問**動畫效果與需求、影片規格、生圖工具與模型、配樂方式**，展示參考影片和選項，再確認作品名稱與版本。可指定 MCP、其他技能或不生圖。想先看動作，可加上「請先提供骨骼分鏡，等我確認再算圖」。

## 發布比例與配樂

在 X（Twitter，x.com）、抖音、TikTok 和小紅書等以手機瀏覽為主的平台發布這類影片時，建議採用 **1:1** 方形畫面。即使在電腦上，X 的閱讀欄寬度也有限，方形畫面能讓奔跑的主體顯得更大。若觀眾主要用電腦觀看，例如在嗶哩嗶哩（bilibili.com）發布，建議採用 **16:9** 橫式畫面。

若由代理配樂，會先提供完整音檔供你試聽。逐首確認後，代理才會將選定的音軌加入影片。也可以只製作無音軌影片，由你自行配樂。

AAC · [奔狗](examples/vanishing-dog-square-v1.aac) · [奔馬](examples/vanishing-gallop-square-v1.aac) · [配樂指南](skills/optical-illusion-video/references/bgm.md)

依照[範例下載方式](skills/optical-illusion-video/examples/running-dog.md)使用 `--asset bgm` 取得兩首 AAC。由代理配樂時，預檢加上 `--with-audio` 檢查 AAC 編碼器。自行配樂可略過。範例的 v1 編號與影片版本無關。

建議搭配輕快、節奏鮮明的背景音樂（BGM）。讓重拍呼應狗掌或馬蹄落地的瞬間，循環播放時也要保持節拍連貫。

## 從骨骼分鏡到成片

[奔狗 v5](skills/optical-illusion-video/references/running-dog.md) 沿用 v4 骨架，改用斜切筆觸。[奔馬 v5](skills/optical-illusion-video/references/gallop-v5.md) 為 38 個部位各自綁定紋理，讓近側腿蓋住肩髖，並依馬蹄著地時相對背景的位移為每隻蹄選定固定紋理。兩個範例均可獨立重建及驗證。

影片預設無縫循環。若速度與片長衝突，代理會列出可選片長與變速幅度，等你決定。[奔狗 v4 分鏡](skills/optical-illusion-video/examples/vanishing-dog-v4/rig-board.png) 也用於 v5。15 秒包含 5 個週期，每個週期 180 格。31 個部位分別綁定紋理，只平滑交界。請分別檢查外輪廓、內部遮擋、暫停時的接縫與解碼後的首尾銜接。

奔馬 v3 將筆觸固定在各骨段的區域座標中。v4 增加固定骨長、反向運動學與馬蹄著地限制。下圖由實際算圖用的姿勢函式產生。青綠與橘色代表近側與遠側，白色代表脊柱與尾巴。檢查分鏡和完整週期後，再綁定紋理、製作測試片並驗證成片。

[v3 骨骼與局部紋理](skills/optical-illusion-video/references/skeletal-animation.md) · [v4 骨骼分鏡與馬蹄著地](skills/optical-illusion-video/references/gallop-v4.md)

![奔馬 v5 骨骼分鏡與分層](skills/optical-illusion-video/examples/vanishing-gallop-v5/rig-board.png)

製作需要 Python 3.10+、NumPy、OpenCV、FFmpeg、ffprobe 與 libx264。在專案根目錄執行下列指令可檢查相依套件與下一版號，不會寫入檔案。移除 `--check-only` 後會嘗試安裝缺少的套件。

```sh
python -B skills/optical-illusion-video/scripts/preflight.py --check-only
python -B skills/optical-illusion-video/scripts/version.py vanishing-dog
```

## 輸出與版本管理

透過[作品索引](output/README.md)查看[消失的奔馬](output/vanishing-gallop/README.md)和[奔跑的狗](output/vanishing-dog/README.md)各版的提示詞、參數與重建指令。執行原始碼可重建舊版，改寫提示詞並指定新版號即可製作變體。[第二版反推提示詞](docs/reverse-prompt.md#v2)以中英文說明從分鏡到雙語技能的流程，並保留首版原文。

Git 保存索引、作品 README、各版原始碼、必要參數與選定分鏡。成片、測試片、快取與可重建素材僅存於本機。重新複製儲存庫後，工具會依 `source/vN/` 接續編號。續做已確認的分鏡時沿用原版號。

```text
output/
├── README.md
└── vanishing-dog/
    ├── README.md
    ├── source/v1/
    ├── analysis/v1/rig-board.png
    ├── assets/v1/                 （按需產生）
    └── vanishing-dog-v1.mp4       （本機成片）
```

## 專案儲存庫

- `GitHub`：[https://github.com/shines77/optical-illusion-video](https://github.com/shines77/optical-illusion-video)
- `Gitee` ：[https://gitee.com/shines77/optical-illusion-video](https://gitee.com/shines77/optical-illusion-video)

## 授權條款

程式碼與文件由 [shines77](mailto:gz_shines@msn.com) 依 [MIT 授權條款](LICENSE)發布。兩首 AAC 採用 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)。參考 MP4 的權利由原權利人保留，本專案未另行授權。

[範例媒體授權](examples/README.md) · [更新紀錄](CHANGELOG.md)
