# note-000-template

小規模から中規模の研究ノートを書くための、日本語 LaTeX ノート用テンプレートです。

このテンプレートは、リポジトリをシンプルで移植しやすい形に保ち、`texnote_001_foundations` や `texnote_002_codes_and_models` のような新しいノート用リポジトリへ簡単に派生できるように設計しています。

## 基本方針

- 最初は本文を `main.tex` に直接書く。
- 再利用する LaTeX 設定は `notestyle.sty` にまとめる。
- PDF は `latexmk main.tex` でビルドする。
- 既定のコンパイル経路は `uplatex + dvipdfmx` とする。
- 生成された PDF や補助ファイルは、原則として main ブランチにコミットしない。
- PDF のビルドと成果物としてのアップロードは GitHub Actions に任せる。

## リポジトリ名の規則

このテンプレートから派生したノート用リポジトリには、次の形式を使います。

```text
texnote_<3桁の番号>_<短い名前>
```

例:

```text
texnote_000_template
texnote_001_foundations
texnote_002_codes_and_models
texnote_003_topology_and_phases
texnote_004_algorithms_for_physics
```

番号は安定した識別子として扱います。短い名前は人間が読みやすくするための説明であり、ノートの成長にともなって多少実態とずれても構いません。

## ディレクトリ構成

```text
texnote_000_template/
├── README.md
├── LICENSE.md
├── .gitignore
├── .gitattributes
├── .latexmkrc
├── main.tex
├── notestyle.sty
├── references.bib
├── figures/
│   └── .gitkeep
└── .github/
    └── workflows/
        └── build.yml
```

## ビルド

次を実行します。

```bash
latexmk main.tex
```

ビルド設定は `.latexmkrc` に定義されています。

想定している LaTeX エンジンは次の組み合わせです。

```text
uplatex + dvipdfmx
```

## 必要なもの

次のツールを含む TeX ディストリビューションをインストールしてください。

- TeX Live または MacTeX
- latexmk
- uplatex
- dvipdfmx
- upbibtex

文書クラスは `jlreq` です。和文には原ノ味フォント（`haranoaji` と `pxchfon`）、欧文と数式には `jlreq` 既定の Latin Modern（Computer Modern 系）を使います。

推奨する構成は次のとおりです。

```text
Windows: TeX Live
macOS: MacTeX
GitHub Actions: TeX Live ベースの action/container
```

## ファイル名の規則

Windows、macOS、Linux ベースの GitHub Actions のあいだで移植性を保つため、ファイル名には次の文字を使うことを推奨します。

- 小文字の英字
- 数字
- ハイフン
- ASCII 文字のみ

よい例:

```text
main.tex
references.bib
toric-code-lattice.pdf
logical-operator-example.png
```

避ける例:

```text
第1節.tex
Toric Code.png
図1_トーリックコード.PNG
```

## LaTeX スタイルの方針

`main.tex` には、文書ごとに固有の内容を書きます。

- タイトル
- 著者
- 日付
- 本文
- 文書固有のマクロ
- 数式記法、リンク、引用に使うパッケージと設定
- 参考文献の呼び出し

公開ページのタイトルと概要は、`main.tex` の `\title` と `abstract` から生成します。公開ページに載せる数式には、KaTeX が扱える記法を使ってください。

`notestyle.sty` には、再利用する設定を書きます。

- 共通パッケージ
- 定理環境
- ボックス環境
- 共通の数学演算子
- 共有する見た目の設定

目安としては、次のように考えると便利です。

```text
複数のノート用リポジトリで再利用するものは notestyle.sty に置く。
現在のノートだけに属するものは main.tex に残す。
```

## デザイン方針（Editorial Neobrutalism）

`notestyle.sty` と `pages/` の見た目は、`xiang-gong3944.github.io` と同じ **Editorial Neobrutalism** をベースにしています。グラデーションやぼかし影を使わず、均一な実線・面・ハードオフセット影で構造を明快に示しつつ、研究ノートとしての読みやすさを優先しています。

### カラーパレット

| カラー名 | HEX | `notestyle.sty` での色名 | 主な用途 |
| :--- | :--- | :--- | :--- |
| Porcelain | `#F4F5F0` | `notestylePorcelain` | カード・チップ・`notebox` 本文の背景 |
| Ink | `#202629` | `notestyleInk` | 文字色、枠線、主役のハード影 |
| Mist Jade | `#C8D9C1` | `notestyleMistJade` | `\section` 見出し帯、`notebox` ヘッダ帯 |
| Deep Jade | `#657A68` | `notestyleDeepJade` | `\subsection`・補題・系の左縦線、`\subsubsection`・例・注意の下線、日付などの補助情報 |
| Cobalt | `#356FA8` | `notestyleCobalt` | ハイパーリンク、参照、図表の主系列 |
| Ritual Gold | `#D7BC35` | `notestyleGold` | タイトル・`notebox` の印章、証明末尾の QED 記号（必ず `Ink` 枠つき・小面積で使用） |

- 可読性を保つため、見出しや定理ラベルの文字色は `Ink` に統一し、`Deep Jade` や `Ritual Gold` は枠・線・印などの構造アクセントとして使います。
- 図表や Web のホバー塗りなど淡い青が欲しい場合は、`github.io` と同じ **Frost Blue (`#A9D5E3`)** を補助色として使えます。

### 見出しと定理環境の階層

見出しは「**帯 → 左縦線 → 下線**」、定理系環境は「**チップ → 下線 → 装飾なし**」の 3 段階で強弱を付けています。

| 強さ | 見出し | 定理系環境 |
| :--- | :--- | :--- |
| 主役 | `\section`（`Mist Jade` 帯＋`Ink` 枠・影） | 定義・定理・命題（`Porcelain` チップ＋`Ink` 枠・影） |
| 補助的なまとまり | `\subsection`（`Deep Jade` 左縦線） | 補題・系（`Deep Jade` 下線） |
| 軽い見出し・補足 | `\subsubsection`（`Deep Jade` 下線） | 例・注意（装飾なし、`Ink` ゴシック太字） |

- `proof` 環境は `Ink` 枠＋`Deep Jade` ハード影のチップと、`Ink` 枠つき `Ritual Gold` の QED 記号で区切ります。
- `abstract` 環境は背景なし・上下の `Deep Jade` 罫線（影なし）とし、タイトルカードと本文見出しのあいだで重くなりすぎないようにしています。
- `figure`・`table` 環境は上下を `Deep Jade` 罫線で区切り、キャプションの「図 1」「表 1」ラベルを `Ink` 枠＋`Deep Jade` 影のチップで表示します。

### 図表を作るときの目安

`figures/` に置く図や TikZ 図・グラフも、同じパレットと線のルールに揃えるとノート全体の統一感が出ます。

- **骨格・文字・軸**: `Ink`（`#202629`）を使い、補助線・グリッド・注釈線には `Deep Jade`（`#657A68`）を使う。
- **面・塗り**: 領域の塗りには `Porcelain`（`#F4F5F0`）や `Mist Jade`（`#C8D9C1`）、データ系列や強調線には `Cobalt`（`#356FA8`）と `Frost Blue`（`#A9D5E3`）を基本にする。
- **強調点**: 特に目立たせたい点や印だけ、`Ink` 枠つきの `Ritual Gold`（`#D7BC35`）を小さく使う（白地の上に黄色単色の線や文字は置かない）。
- **仕上げ**: グラデーションやぼかし影は避け、均一な実線とシャープな輪郭でまとめる。TikZ を使う場合は `notestyle.sty` で定義済みの色名（`notestyleInk` など）をそのまま参照できます。

## PDF の扱い

生成された PDF は、原則として main ブランチにコミットしません。

代わりに、GitHub Actions で PDF をビルドし、成果物としてアップロードします。

将来的に公開配布が重要になった場合は、次のような方法を検討します。

- GitHub Releases に PDF を添付する。
- GitHub Pages で PDF を公開する。
- コンパイル済み PDF 用の別ブランチを維持する。

## GitHub Actions

初期のワークフローは、次のことだけを行うようにします。

1. push、pull request、または手動実行で起動する。
2. `main.tex` をコンパイルする。
3. 生成された PDF を成果物としてアップロードする。

自動リリースへのアップロードや GitHub Pages へのデプロイのような複雑なワークフローは、基本テンプレートが安定してから追加します。

## このテンプレートから新しいリポジトリを作った後に行うこと

1. `texnote_<番号>_<名前>` の規則に従ってリポジトリ名を変更する。
2. `main.tex` のタイトル、著者、日付を編集する。
3. `main.tex` の導入文を置き換える。
4. 図を `figures/` に追加する。
5. 文献情報を `references.bib` に追加する。
6. ローカルで `latexmk main.tex` が動作することを確認する。
7. GitHub に push し、GitHub Actions で PDF がビルドされることを確認する。

## ライセンス

このテンプレートは MIT License で配布することを想定しています。

派生したノート用リポジトリでは、目的に応じてライセンスを選んでください。

- MIT License: 再利用可能なテンプレートやコードに近い内容に適しています。
- CC BY 4.0: 公開して共有する文章に適しています。
- CC BY-SA 4.0: 継承ライセンスを求める文章に適しています。
- ライセンスなし: 既定では all rights reserved になります。公開再利用を想定する場合は非推奨です。
