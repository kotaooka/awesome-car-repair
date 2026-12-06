# 開発者向け

## しくみ

| ファイル | 役割 |
|---|---|
| `data/sites.yml` | 一覧の元データ（ここだけを直す） |
| `scripts/build_readme.py` | `data/sites.yml` から README の表（`<!-- LIST:START -->`〜`<!-- LIST:END -->`）と掲載数のバッジを作る |
| `scripts/add_from_issue.py` | Issue の本文を読み取り、確かめて `data/sites.yml` に追加する |
| `scripts/validate.py` | 元データの決まりと、README が最新かを確かめる |
| `scripts/check_links.py` | 載っている URL を開いて、リンク切れを探す |
| `.github/ISSUE_TEMPLATE/add-site.yml` | 追加の Issue フォーム（ラベル「サイト追加」が付く） |
| `.github/workflows/add-site.yml` | Issue の投稿から PR を作る。失敗したら理由を Issue にコメントする |
| `.github/workflows/ci.yml` | main への push と PR でテストと検証を走らせる |
| `.github/workflows/security.yml` | 秘密情報の漏れと依存の脆弱性の検査 |
| `.github/workflows/link-check.yml` | 毎週月曜（日本時間 9 時）と手動でリンク切れを検査し、見つかれば Issue「リンク切れの報告」を作る |

## Issue から PR ができるまで

1. Issue フォームで投稿されると（`opened`）、またはラベル「サイト追加」が付けられると（`labeled`）、`add-site.yml` が動く
2. `add_from_issue.py` が本文の見出し（`### サイト名` など、フォームの順）から値を読み、検証して `data/sites.yml` に足す
3. `build_readme.py` で README を作り直し、`validate.py` で確かめる
4. `peter-evans/create-pull-request` がブランチ `add-site/issue-<番号>` に PR を作り、本文に `Closes #<番号>` を入れる
5. Issue の編集（`edited`）では、まだ PR が無いときだけやり直す。PR ができたあとの編集は反映しない（確かめたあとの差し替えを防ぐため）

Issue 本文は信用しない値として扱う。workflow では `${{ }}` で `run` に埋め込まず、環境変数で渡す。README では Markdown の記号をエスケープし、`< >` は文字として出す。Issue へのコメントに投稿された値は書かない。

Bot（`GITHUB_TOKEN`）が作った PR では `ci.yml` が走らないため、同じ検証を `add-site.yml` の中でも行っている。PR を作るには、リポジトリの設定「Allow GitHub Actions to create and approve pull requests」を有効にしておく。

## リンク切れの検査

`link-check.yml` が毎週月曜の 0 時（UTC）に `check_links.py` を動かす。Actions の画面から手動でも動かせる。

- 404・410・500 番台（503 を除く）と、名前が引けない（DNS）・接続を断られるものを「リンク切れの疑い」とする。失敗したら 10 秒おいてもう一度だけ確かめる
- 401・403・405・406・429・503 と、タイムアウト・途中での切断・TLS のエラーは、ボット対策で GitHub のサーバーからのアクセスを拒んでいることが多いので、切れとは数えない（手元では開けるのに Actions では切れると出たサイトがあったため）
- 報告には、HTTP の状態コードか、接続のエラーの中身を書く
- リンク切れがあれば、ラベル「要確認」の Issue「リンク切れの報告」を作る（開いていれば追記する）。全部が開けるようになったら、その Issue を閉じる
- 載せるかどうかの判断は人がする。Issue を見たら、ブラウザで開いて確かめてから直すか外す

手元で動かすときは `python scripts/check_links.py`。

## 手元で確かめる

Python 3.12 以上を使う（CI と同じ。3.10 では `urlsplit` の挙動が違う）。

```sh
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt pytest==8.3.4
.venv/Scripts/python -m pytest -q
.venv/Scripts/python scripts/validate.py
python scripts/check-leaks.py .
```

`data/sites.yml` を手で直したら、`python scripts/build_readme.py` で README を作り直してからコミットする。
