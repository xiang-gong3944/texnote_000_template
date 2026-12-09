# note-000-template

小規模から中規模の研究ノートを書くための、日本語 LaTeX ノート用テンプレートです。

## ノートを書く

1. `main.tex` のタイトル、著者、日付、概要、本文を置き換えます。
2. 図は `figures/` に置き、文献情報は `references.bib` に追加します。
3. 複数のノートで共通に使う組版設定は `notestyle.sty` にまとめます。

定理と補足ボックスは `\begin{theorem}[定理名]` と `\begin{notebox}[補足]` で書けます。[組版サンプル](main.tex)

追加ファイルの名前には、移植性のため半角の小文字・数字・ハイフンを推奨します。

## PDF を作る

`latexmk`、`uplatex`、`dvipdfmx`、`upbibtex` を含む TeX Live または MacTeX が必要です。文書クラスには `jlreq`、和文フォントには原ノ味（`haranoaji` と `pxchfon`）を使います。

```bash
latexmk main.tex
```

ビルド設定は `.latexmkrc` にあり、生成された PDF は `out/main.pdf` に出力されます。

## GitHub Pages で公開する

初回は Settings → Pages の Source で **GitHub Actions** を選びます。`main` に push すると、PDF と案内ページが公開されます。公開 URL は Actions のデプロイ結果で確認できます。[公開ワークフロー](.github/workflows/pages.yml)

案内ページには、`main.tex` の `\title` と `abstract` から取り出したタイトル・概要、および PDF を開くリンクを載せます。タイトルや概要の数式には KaTeX が扱える記法を使ってください。

## 図表の配色

輪郭、補助線、データ系列の色をそろえると、異なる図でも読み方が一貫します。

| 色 | HEX | TikZ の色名 | 図表での用途 |
| --- | --- | --- | --- |
| Ink | `#202629` | `notestyleInk` | 輪郭・文字・軸、強調点の枠 |
| Deep Jade | `#657A68` | `notestyleDeepJade` | 補助線・グリッド・注釈線 |
| Porcelain | `#F4F5F0` | `notestylePorcelain` | 領域の背景・淡い塗り |
| Mist Jade | `#C8D9C1` | `notestyleMistJade` | 領域の塗り分け |
| Cobalt | `#356FA8` | `notestyleCobalt` | 主系列・強調線 |
| Frost Blue | `#A9D5E3` | 必要に応じて定義 | 補助系列・淡い青の塗り |
| Ritual Gold | `#D7BC35` | `notestyleGold` | 注目させたい点や印 |

Ritual Gold は Ink の枠で囲んだ小さな点や印に使います。白地の線や文字には Ink や Cobalt を使います。

`notestyle.sty` の色名は TikZ でそのまま使えます。たとえばブロッホ球では、輪郭に Ink、補助線に Deep Jade、状態ベクトルに Cobalt、先端の点に Ink で縁取った Ritual Gold を使っています。[TikZ の作例](figures/bloch-sphere.tex)

## ライセンス

[MIT License](LICENSE.md)
