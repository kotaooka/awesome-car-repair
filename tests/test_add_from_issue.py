import pytest

from add_from_issue import add_entry, entry_from_issue, parse_issue_body

BODY = """### サイト名

テスト部品通販

### URL

https://example.com/parts/

### カテゴリ

部品販売

### 説明

国産車の消耗品を
扱う通販

### 対応メーカー

国産全般
"""

OLD_FORM_BODY = BODY + """
### 料金

無料

### 地域

国内
"""

EXISTING = [
    {
        "name": "既存サイト",
        "url": "https://Existing.example.org/",
        "category": "修理書",
        "description": "既存",
        "makers": "全メーカー",
    }
]


def test_parse_issue_body_reads_each_heading():
    fields = parse_issue_body(BODY)
    assert fields["サイト名"] == "テスト部品通販"
    assert fields["URL"] == "https://example.com/parts/"
    assert fields["説明"] == "国産車の消耗品を\n扱う通販"


def test_parse_issue_body_treats_no_response_as_empty():
    fields = parse_issue_body("### サイト名\n\n_No response_\n")
    assert fields["サイト名"] == ""


def test_parse_issue_body_handles_crlf():
    fields = parse_issue_body(BODY.replace("\n", "\r\n"))
    assert fields["対応メーカー"] == "国産全般"


def test_entry_from_issue_maps_fields_and_flattens_newlines():
    entry = entry_from_issue(BODY)
    assert entry == {
        "name": "テスト部品通販",
        "url": "https://example.com/parts/",
        "category": "部品販売",
        "description": "国産車の消耗品を 扱う通販",
        "makers": "国産全般",
    }


def test_old_form_price_and_region_are_ignored():
    assert entry_from_issue(OLD_FORM_BODY) == entry_from_issue(BODY)


def test_add_entry_appends_valid_entry():
    result = add_entry(EXISTING, entry_from_issue(BODY))
    assert len(result) == 2
    assert len(EXISTING) == 1


def test_add_entry_rejects_duplicate_url_ignoring_case_and_slash():
    body = BODY.replace("https://example.com/parts/", "https://existing.example.org")
    with pytest.raises(ValueError, match="すでに載っています"):
        add_entry(EXISTING, entry_from_issue(body))


def test_add_entry_rejects_http():
    body = BODY.replace("https://example.com/parts/", "http://example.com/")
    with pytest.raises(ValueError, match="https://"):
        add_entry(EXISTING, entry_from_issue(body))


def test_add_entry_rejects_missing_field():
    body = BODY.replace("国産全般", "_No response_")
    with pytest.raises(ValueError, match="対応メーカー"):
        add_entry(EXISTING, entry_from_issue(body))


def test_only_known_headings_split_fields():
    body = BODY.replace("国産車の消耗品を\n扱う通販", "### URL\n\n消耗品")
    fields = parse_issue_body(body)
    assert fields["URL"] == "https://example.com/parts/"
    assert "### URL" in fields["説明"]


def test_add_entry_error_does_not_echo_issue_name():
    body = BODY.replace("テスト部品通販", "@someone").replace(
        "https://example.com/parts/", "https://existing.example.org"
    )
    with pytest.raises(ValueError) as e:
        add_entry(EXISTING, entry_from_issue(body))
    assert "@someone" not in str(e.value)
