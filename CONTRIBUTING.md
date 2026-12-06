# 追加・修正のしかた

## Issue から追加する（おすすめ）

1. [サイトを追加](https://github.com/kotaooka/awesome-car-repair/issues/new?template=add-site.yml) のフォームに記入して送信する
2. 数十秒で、一覧に追加する PR が自動で作られ、Issue にリンクがコメントされる（PR ができたあとに Issue を編集しても反映されない。直したいときは PR にコメントする）
3. 管理者がマージすると一覧に載り、Issue は自動で閉じる

## 載せる基準

- 自動車の修理・整備に役立つ（修理書・取扱説明書・部品検索・部品販売・診断・ツール）
- `https://` で開ける、今も動いているサイト
- 説明は宣伝文句ではなく、何ができるかを書く

## 入力の決まり

| 項目 | 決まり |
|---|---|
| サイト名 | 60 字以内 |
| URL | `https://` で始まる。すでに載っている URL は不可（ドメインの大文字小文字と末尾の `/` の違いは同じとみなす）。空白や `( ) [ ] < >` は使えない |
| カテゴリ | 修理書／取扱説明書／部品検索／部品販売／診断・ツール |
| 説明 | 80 字以内 |
| 対応メーカー | 自由記述（例：トヨタ・レクサス、国産全般、全メーカー） |
| 料金 | 無料／一部有料／有料 |
| 地域 | 国内／海外 |

## 手で直す（PR を送る）

`data/sites.yml` を直し、README を作り直して確かめてから PR を送ってください。README の表は手で書き換えないでください。

```sh
pip install -r requirements.txt pytest
python scripts/build_readme.py
python scripts/validate.py
python -m pytest -q
```
