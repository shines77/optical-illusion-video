# Optical Illusion Video

[![Release](https://img.shields.io/github/v/release/shines77/optical-illusion-video?label=release&color=111111)](https://github.com/shines77/optical-illusion-video/releases/latest) [![Stars](https://img.shields.io/github/stars/shines77/optical-illusion-video?style=flat&color=111111)](https://github.com/shines77/optical-illusion-video/stargazers)  [![License](https://img.shields.io/badge/license-MIT-111111)](LICENSE)<br>

| [简体中文](README.md) | [繁體中文](README.zh-TW.md) | [English](README.en.md) | [Français](README.fr.md) | [Español](README.es.md) | [Deutsch](README.de.md) | [Русский](README.ru.md) | [Ελληνικά](README.el.md) | [العربية](README.ar.md) | 日本語 | [한국어](README.ko.md) | [Tiếng Việt](README.vi.md) |

**動画を一時停止すると、走っていた犬が消えます。** Optical Illusion Video は、動きで姿が浮かび上がる映像や、仮現運動、回転の逆転、遠近感、色、模様による錯視を制作する AI エージェント向けスキルです。中国語版と英語版はいずれも `1.0.0` です。

**[オリジナルの犬の動画を再生して一時停止する](examples/GPT-6.3-Astra-running-dog.mp4)**

この再現例では、色の付いた短い線が犬の骨格に合わせて動き、背景は左へ流れます。両者の色や大きさ、密度の分布はほぼ同じです。同じ方向に動く線の集まりが犬の輪郭を描き、一時停止するとその手がかりが消えます。

## 使い方

[简体中文 · optical-illusion-video](skills/optical-illusion-video/SKILL.md) · [English · optical-illusion-video-en](skills/optical-illusion-video-en/SKILL.md)

言語を一つ選び、エージェントに該当する `SKILL.md` を読ませるか、スキルのフォルダー全体をアプリのスキル用ディレクトリにコピーします。Codex の場合は `~/.codex/skills/` です。スクリプト、参考資料、サンプルも一緒に配置してください。

両方のスキルでワークスペースの `examples/` にある[参照動画](skills/optical-illusion-video-en/examples/running-dog.md)を共有します。初回にサイズと SHA-256 を検証します。完全なクローンならオフラインで利用できます。ファイルがない場合は認証なしで元ファイルを取得します。簡体字中国語の依頼では Gitee、それ以外は GitHub を先に試し、失敗したらもう一方に切り替えます。Python でのダウンロードが 3 回とも失敗した場合に限り、スクリプトは curl が利用できるか確認します。未インストールの場合はインストールを試み、curl で両サイトを同じ順序で再試行します。それでもダウンロードできない場合は、エージェントが両リポジトリの `examples/` ディレクトリへのリンクと保存先を案内します。どちらかのディレクトリを開き、`GPT-6.3-Astra-running-dog.mp4` を選択して動画をダウンロードしてください。

エージェントにインストールを依頼することもできます。

```text
https://github.com/shines77/optical-illusion-video/tree/master/skills/optical-illusion-video-en のスキルを現在のリポジトリまたはワークスペースにインストールしてください。
```

スキルが使えるセッションで次のように依頼します。

```text
$optical-illusion-video-en
馬が疾走する様子を、画面比率 1:1、解像度 1080x1080、60 fps、15 秒の MP4 動画にしてください。
```

スキル名だけでも呼び出せます。エージェントが**表現したい効果と動作、動画の仕様、画像生成ツールとモデル、BGM の制作方法**を尋ね、参考動画と選択肢を示してから、作品名とバージョンを確認します。MCP、別のスキル、画像生成なしも選べます。先に動きを確認するには「骨格の絵コンテを見せて、承認後にレンダリングしてください」と付け加えます。

## 投稿先に合わせた画面比率と音楽

X（Twitter、x.com）、抖音（Douyin）、TikTok、小紅書（Xiaohongshu）などのスマートフォン向けフィードにこの種の錯視動画を投稿する場合は、正方形の **1:1** がおすすめです。X は PC でも投稿欄の幅が限られるため、正方形にすると走る動物をより大きく見せられます。哔哩哔哩（Bilibili、bilibili.com）などで PC からの視聴を主に想定する場合は、横長の **16:9** をおすすめします。

エージェントに作曲を依頼すると、まず音源を最初から最後まで試聴できます。曲ごとに承認を得てから動画に追加します。音声トラックのない動画を受け取り、自分で音楽を付けることもできます。

AAC · [走る犬](examples/vanishing-dog-square-v1.aac) · [疾走する馬](examples/vanishing-gallop-square-v1.aac) · [音楽制作ガイド](skills/optical-illusion-video-en/references/bgm.md)

[ダウンロード手順](skills/optical-illusion-video-en/examples/running-dog.md)に従い、`--asset bgm` で AAC 音源を 2 曲取得します。エージェントが音楽を付ける場合は事前チェックに `--with-audio` を追加し、AAC エンコーダーを確認します。音源の v1 は動画のバージョンとは別の番号です。

リズムのはっきりした軽快な BGM を選び、犬の足や馬のひづめが着地する瞬間に強拍を合わせます。ループのつなぎ目でも拍が途切れないようにします。

## 骨格の絵コンテから動画へ

[犬の v5](skills/optical-illusion-video-en/references/running-dog.md) は v4 の骨格を引き継ぎ、先端を斜めに切った筆跡を使います。[馬の v5](skills/optical-illusion-video-en/references/gallop-v5.md) は 38 の部位に個別のテクスチャを割り当て、手前の脚が肩と腰に重なるようにします。接地時の背景との相対変位から、ひづめごとに使う模様の範囲を選んで固定します。どちらの作例も単独で再現し、検証できます。

標準では継ぎ目なくループします。速度と長さを両立できない場合は、長さや速度の変更案から選べます。[犬の v4 の絵コンテ](skills/optical-illusion-video-en/examples/vanishing-dog-v4/rig-board.png) は v5 でも使用します。180 フレームの動きを 15 秒間に 5 回繰り返します。31 の部位に別々のテクスチャを割り当て、境界だけを滑らかにします。輪郭、部位の重なり、静止時の継ぎ目、デコード後のループのつながりを個別に確認します。

馬の例では、v3 で各ボーンのローカル座標に線を固定し、v4 で骨の長さを一定に保つ処理、逆運動学、ひづめの接地制約を導入しました。絵コンテには本番と同じポーズ関数を使っています。青緑は手前、オレンジは奥、白は背骨と尾を表します。動きを一周期確認してから、テクスチャを割り当て、短い試作と完成版を検証します。

[v3 の骨格とローカルテクスチャ](skills/optical-illusion-video-en/references/skeletal-animation.md) · [v4 の絵コンテとひづめの接地](skills/optical-illusion-video-en/references/gallop-v4.md)

![馬の v5 の絵コンテとレイヤー構成](skills/optical-illusion-video-en/examples/vanishing-gallop-v5/rig-board.png)

Python 3.10 以上、NumPy、OpenCV、FFmpeg、ffprobe、libx264 が必要です。リポジトリのルートで以下を実行すると、ファイルを作成せずに依存関係と次のバージョン番号を確認できます。`--check-only` を外すと不足分のインストールを試みます。

```sh
python -B skills/optical-illusion-video-en/scripts/preflight.py --check-only
python -B skills/optical-illusion-video-en/scripts/version.py vanishing-dog
```

## 出力とバージョン管理

[作品一覧](output/README.md)から[馬](output/vanishing-gallop/README.md)と[犬](output/vanishing-dog/README.md)の各版のプロンプト、設定、再現コマンドを確認できます。保存済みのスクリプトで旧版を再現し、別案を作るときはプロンプトを編集して新しい版番号を付けます。[プロジェクト用プロンプト第 2 版](docs/reverse-prompt.md#v2)には絵コンテから 2 言語のスキル作成までの手順を中国語と英語で収録し、初版も残しています。

Git には一覧、README、各版のソース、必要なパラメータと選んだ絵コンテを保存します。完成動画、試作、キャッシュ、再生成できる素材はローカルに置きます。クローン後は `source/vN/` から次の版番号を判定します。承認済みの絵コンテで制作を再開するときは同じ版番号を使います。

```text
output/
├── README.md
└── vanishing-dog/
    ├── README.md
    ├── source/v1/
    ├── analysis/v1/rig-board.png
    ├── assets/v1/                 （必要に応じて生成）
    └── vanishing-dog-v1.mp4       （ローカルの完成動画）
```

## プロジェクトのリポジトリ

- `GitHub` [https://github.com/shines77/optical-illusion-video](https://github.com/shines77/optical-illusion-video)
- `Gitee` [https://gitee.com/shines77/optical-illusion-video](https://gitee.com/shines77/optical-illusion-video)

## ライセンス

[shines77](mailto:gz_shines@msn.com) が公開するコードとドキュメントには [MIT ライセンス](LICENSE)、2 曲の AAC 音源には [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) が適用されます。参考動画 MP4 の権利は原権利者に帰属し、本プロジェクトは追加の利用許諾を行いません。

[メディアの利用条件](examples/README.md) · [変更履歴](CHANGELOG.md)
