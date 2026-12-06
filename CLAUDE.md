# CLAUDE.md

- 元データは `data/sites.yml`。README の `<!-- LIST:START -->`〜`<!-- LIST:END -->` は `python scripts/build_readme.py` で作る（手で書かない）
- 確かめ方：`python -m pytest -q` と `python scripts/validate.py`
- 手元では `.venv` を使う（Windows：`.venv/Scripts/python`）。`pip install -r requirements.txt pytest==8.3.4`。CI は Python 3.12 なので、手元でも 3.12 以上で確かめる（3.10 と `urlsplit` の挙動が違う）
- コミットの作者：kotaooka <115392256+kotaooka@users.noreply.github.com>
- Actions が PR を作るには、リポジトリの設定「Allow GitHub Actions to create and approve pull requests」が要る（設定済み）
- GITHUB_TOKEN で作られた PR では CI が走らない。そのため add-site.yml の中で検証している
- 版番号・Release は無い
