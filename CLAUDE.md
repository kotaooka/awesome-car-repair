# CLAUDE.md

自動車の修理に役立つサイト（診断ツール・修理事例・修理書・部品検索・部品販売・工具・リコール）のリンク集。対象はセミプロ。Issue フォームの投稿から GitHub Actions が PR を作る。使う人向けの説明は README.md、しくみは `docs/development.md`、仕様は SPEC.md。

## 作業ルール
- 作業の進め方・確かめ方・Issue・コミットの規則は app-dev-workflow スキルに従う。ここにはこのリポジトリ固有のことだけを書く。
- 確かめ方：`python -m pytest -q`、`python scripts/validate.py`、`python scripts/check-leaks.py .`。リンク切れは `python scripts/check_links.py`（毎週 Actions でも動く）。Issue から PR ができる流れは、実リポジトリで Issue を投稿して確かめる。
- README は使う人向け、開発の手順は `docs/development.md`。
- 元データは `data/sites.yml`。README の `<!-- LIST:START -->`〜`<!-- LIST:END -->` と掲載数のバッジは `python scripts/build_readme.py` で作る（手で書かない）。
- 初期データやサイトを手で足すときは、公式ページを開いて確かめたものだけを載せる。メーカーの修理書を無断で公開しているおそれのあるサイトは載せない。

## コミット
- 作者・コミッタは `kotaooka <115392256+kotaooka@users.noreply.github.com>`。コミット前に次を実行する。
  ```
  git config user.name "kotaooka"
  git config user.email "115392256+kotaooka@users.noreply.github.com"
  ```

## この PC（Windows 11）の環境
- PC のユーザー名を含むパスは `CLAUDE.local.md`（`.gitignore` 済み）に書く。ここには公開してよいことだけを書く。
- 手元では `.venv` を使う（`.venv/Scripts/python`）。`pip install -r requirements.txt pytest==8.3.4`。CI は Python 3.12 なので、手元でも 3.12 以上で確かめる（3.10 と `urlsplit` の挙動が違う）。
- Git Bash のヒアドキュメントで Python のコードを書くと、2 つ続けたバックスラッシュが 1 つになることがある。バックスラッシュを含むコードはファイルを直接編集する。

## GitHub
- Actions が PR を作るには、リポジトリの設定「Allow GitHub Actions to create and approve pull requests」が要る（設定済み）。
- Bot（GITHUB_TOKEN）が作った PR では CI が走らない。そのため add-site.yml の中でも検証している。
- ラベル：サイト追加（Issue フォームが付け、workflow の起動条件になる）、修正依頼、不具合、改善、要確認。

## リリース
- 版番号・Release は無い（配布物の無いリンク集）。main へのマージで README が更新されれば反映済み。
