import sys

from sites import CATEGORIES, README, load, sort_key

START = "<!-- LIST:START -->"
END = "<!-- LIST:END -->"


MARKDOWN_PUNCT = set("\\`*_[]()!|#~")


def cell(text):
    text = " ".join(str(text).split())
    text = "".join("\\" + c if c in MARKDOWN_PUNCT else c for c in text)
    return text.replace("<", "&lt;").replace(">", "&gt;")


def link_text(text):
    return cell(text)


def sort_entries(entries):
    return sorted(entries, key=sort_key)


def render_list(entries):
    parts = []
    for category in CATEGORIES:
        items = sort_entries([e for e in entries if e["category"] == category])
        parts.append(f"## {category}\n")
        if not items:
            parts.append("まだありません。[追加の提案](#追加のしかた)をお待ちしています。\n")
            continue
        rows = [
            "| サイト | 説明 | 対応メーカー | 料金 | 地域 |",
            "|---|---|---|---|---|",
        ]
        for e in items:
            rows.append(
                f"| [{link_text(e['name'])}]({e['url']}) | {cell(e['description'])} | "
                f"{cell(e['makers'])} | {cell(e['price'])} | {cell(e['region'])} |"
            )
        parts.append("\n".join(rows) + "\n")
    return "\n".join(parts)


def replace_list(readme, body):
    if START not in readme or END not in readme:
        raise ValueError("README.md に LIST:START / LIST:END の目印がありません")
    head, rest = readme.split(START, 1)
    _, tail = rest.rsplit(END, 1)
    return f"{head}{START}\n{body}\n{END}{tail}"


def build(entries):
    return replace_list(README.read_text(encoding="utf-8"), render_list(entries).rstrip("\n"))


def main():
    README.write_text(build(load()), encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
