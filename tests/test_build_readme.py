import pytest

from build_readme import render_list, replace_list, sort_entries

A = {
    "name": "Zサイト",
    "url": "https://z.example.com/",
    "category": "修理書",
    "description": "a|b",
    "makers": "全メーカー",
}
B = {**A, "name": "Bサイト [公式]", "url": "https://b.example.com/"}
C = {**A, "name": "通販", "url": "https://c.example.com/", "category": "部品販売"}


def test_sort_by_name():
    assert [e["name"] for e in sort_entries([A, B])] == ["Bサイト [公式]", "Zサイト"]


def test_render_has_sections_in_fixed_order_and_escapes():
    text = render_list([C, A, B])
    assert text.index("## 診断・ツール") < text.index("## 修理事例") < text.index("## 修理書") < text.index("## 部品検索") < text.index("## 部品販売")
    assert r"| [Bサイト \[公式\]](https://b.example.com/) |" in text
    assert r"a\|b" in text
    assert "| サイト | 説明 | 対応メーカー |\n|---|---|---|" in text
    assert "料金" not in text and "地域" not in text
    assert text.index("Bサイト") < text.index("Zサイト")


def test_empty_category_shows_placeholder():
    text = render_list([A])
    part = text.split("## 部品検索")[1].split("## 部品販売")[0]
    assert "まだありません" in part


def test_replace_list_only_touches_marked_region():
    readme = "head\n<!-- LIST:START -->\nold\n<!-- LIST:END -->\ntail\n"
    out = replace_list(readme, "new")
    assert out == "head\n<!-- LIST:START -->\nnew\n<!-- LIST:END -->\ntail\n"


def test_replace_list_requires_markers():
    with pytest.raises(ValueError):
        replace_list("no markers", "x")


def test_markdown_and_html_in_text_are_escaped():
    evil = {**A, "description": "[x](https://evil.example) ![t](https://t.example/p.png) <img src=x> <!--"}
    text = render_list([evil])
    assert "](https://evil.example)" not in text
    assert "<img" not in text
    assert "<!--" not in text.split("|", 1)[1]


def test_end_marker_inside_cell_does_not_break_rebuild():
    evil = {**A, "description": "<!-- LIST:END -->"}
    readme = "head\n<!-- LIST:START -->\n<!-- LIST:END -->\ntail\n"
    once = replace_list(readme, render_list([evil]))
    twice = replace_list(once, render_list([evil]))
    assert once == twice


def test_update_count_badge_rewrites_number():
    from build_readme import update_count_badge

    readme = '<img src="https://img.shields.io/badge/%E6%8E%B2%E8%BC%89-3_%E4%BB%B6-b5472b?style=flat" alt="掲載 3 件">'
    out = update_count_badge(readme, 22)
    assert "%E6%8E%B2%E8%BC%89-22_%E4%BB%B6-b5472b" in out
    assert 'alt="掲載 22 件"' in out
    assert update_count_badge(out, 22) == out


def test_recall_comes_last_and_no_manual_section():
    tool = {**A, "name": "ツール", "url": "https://tool.example.com/", "category": "診断・ツール"}
    text = render_list([A, C, tool])
    assert text.index("## 部品販売") < text.index("## 工具") < text.index("## リコール")
    assert "## 取扱説明書" not in text
    assert "[ツール](https://tool.example.com/)" in text.split("## 診断・ツール")[1]
