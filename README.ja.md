# Optical Illusion Video

[![Release](https://img.shields.io/github/v/release/shines77/optical-illusion-videos-releases?label=release&color=111111)](https://github.com/shines77/optical-illusion-videos-releases/releases/latest) [![Stars](https://img.shields.io/github/stars/shines77/optical-illusion-videos?style=flat&color=111111)](https://github.com/shines77/optical-illusion-videos/stargazers)  [![License](https://img.shields.io/badge/license-MIT-111111)](LICENSE)<br>

| [简体中文](README.md) | [繁體中文](README.zh-TW.md) | [English](README.en.md) | [Français](README.fr.md) | [Español](README.es.md) | [Deutsch](README.de.md) | [Русский](README.ru.md) | [Ελληνικά](README.el.md) | [العربية](README.ar.md) | 日本語 | [한국어](README.ko.md) | [Tiếng Việt](README.vi.md) |

**動画を一時停止すると、走っていた犬が消えます。** Optical Illusion Video は、動きで姿が浮かび上がる映像や、仮現運動、回転の逆転、遠近感、色、模様による錯視を制作する AI エージェント向けスキルです。中国語版と英語版はいずれも `1.0.0` です。

**[オリジナルの犬の動画を再生して一時停止する](skills/optical-illusion-video-en/examples/running-dog.mp4)**

この再現例では、色の付いた短い線が犬の骨格に合わせて動き、背景は左へ流れます。両者の色や大きさ、密度の分布はほぼ同じです。同じ方向に動く線の集まりが犬の輪郭を描き、一時停止するとその手がかりが消えます。

## 使い方

[简体中文 · optical-illusion-video](skills/optical-illusion-video/SKILL.md) · [English · optical-illusion-video-en](skills/optical-illusion-video-en/SKILL.md)

言語を一つ選び、エージェントに該当する `SKILL.md` を読ませるか、スキルのフォルダー全体をアプリのスキル用ディレクトリにコピーします。Codex の場合は `~/.codex/skills/` です。スクリプト、参考資料、サンプルも一緒に配置してください。

エージェントにインストールを依頼することもできます。

```text
https://github.com/shines77/optical-illusion-video/tree/master/skills/optical-illusion-video-en のスキルを現在のリポジトリまたはワークスペースにインストールしてください。
```

スキルが使えるセッションで次のように依頼します。

```text
$optical-illusion-video-en
疾走する馬を描いた 16:9、1080p、60 fps、15 秒の MP4 動画を作ってください。
```

スキル名だけでも呼び出せます。エージェントが**表現したい効果と動作、動画の仕様、画像生成ツールとモデル**を尋ね、参考動画と選択肢を示してから、作品名とバージョンを確認します。MCP、別のスキル、画像生成なしも選べます。先に動きを確認するには「骨格の絵コンテを見せて、承認後にレンダリングしてください」と付け加えます。

## 骨格の絵コンテから動画へ

馬の例では、v3 で各ボーンのローカル座標に線を固定し、v4 で骨の長さを一定に保つ処理、逆運動学、ひづめの接地制約を導入しました。絵コンテには本番と同じポーズ関数を使っています。青緑は手前、オレンジは奥、白は背骨と尾を表します。動きを一周期確認してから、テクスチャを割り当て、短い試作と完成版を検証します。

[v3 の骨格とローカルテクスチャ](skills/optical-illusion-video-en/references/skeletal-animation.md) · [v4 の絵コンテとひづめの接地](skills/optical-illusion-video-en/references/gallop-v4.md)

![v4 の絵コンテとひづめの接地](skills/optical-illusion-video-en/examples/vanishing-gallop-v4/rig-board.png)

Python 3.10 以上、NumPy、OpenCV、FFmpeg、ffprobe、libx264 が必要です。リポジトリのルートで以下を実行すると、ファイルを作成せずに依存関係と次のバージョン番号を確認できます。`--check-only` を外すと不足分のインストールを試みます。

```sh
python -B skills/optical-illusion-video-en/scripts/preflight.py --check-only
python -B skills/optical-illusion-video-en/scripts/version.py vanishing-dog
```

## 出力とバージョン管理

作品ごとに `output/{video_title}/` を使います。素材、再実行用スクリプト、試作、診断結果は `v1` から版ごとに保存します。以下はローカルの出力例です。生成動画や制作履歴はリポジトリに含まれません。

```text
output/vanishing-dog/
├── assets/v1/
├── source/v1/
├── analysis/v1/
└── vanishing-dog-v1.mp4
```

## プロジェクトのリポジトリ

- `GitHub` [https://github.com/shines77/optical-illusion-video](https://github.com/shines77/optical-illusion-video)
- `Gitee` [https://gitee.com/shines77/optical-illusion-video](https://gitee.com/shines77/optical-illusion-video)

## ライセンス

[shines77](mailto:gz_shines@msn.com) によるプロジェクトです。[MIT ライセンス](LICENSE)を採用しています。
