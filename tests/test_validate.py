from validate import validate_entries

GOOD = {
    "name": "サイト",
    "url": "https://example.com/",
    "category": "修理書",
    "description": "説明",
    "makers": "全メーカー",
    "price": "無料",
    "region": "国内",
}


def make(**kw):
    return {**GOOD, **kw}


def test_valid_entry_has_no_errors():
    assert validate_entries([GOOD]) == []


def test_reports_each_bad_value():
    errors = validate_entries(
        [make(category="雑談", price="タダ", region="宇宙", url="ftp://x")]
    )
    text = "\n".join(errors)
    for word in ["カテゴリ", "料金", "地域", "URL"]:
        assert word in text


def test_rejects_url_without_host_or_with_spaces():
    assert validate_entries([make(url="https://")])
    assert validate_entries([make(url="https://exa mple.com")])
    assert validate_entries([make(url="https://example.com/<script>")])


def test_rejects_too_long_name_and_description():
    assert validate_entries([make(name="あ" * 61)])
    assert validate_entries([make(description="あ" * 81)])
    assert validate_entries([make(name="あ" * 60, description="あ" * 80)]) == []


def test_rejects_duplicates():
    errors = validate_entries([GOOD, make(url="https://EXAMPLE.com")])
    assert any("すでに載っています" in e for e in errors)


def test_rejects_missing_and_unknown_keys():
    entry = dict(GOOD)
    del entry["makers"]
    assert validate_entries([entry])
    assert validate_entries([make(extra="x")])


def test_rejects_url_with_markdown_breaking_chars():
    for url in ["https://a.com)[p](https://evil.com", "https://a.com/[x]", r"https://a.com/\x"]:
        assert validate_entries([make(url=url)]), url


def test_rejects_control_and_bidi_characters():
    assert validate_entries([make(name="abc‮def")])
    assert validate_entries([make(description="a​b")])


def test_error_messages_do_not_echo_user_values():
    errors = validate_entries([make(category="@someone", price="@someone", region="@someone")])
    assert errors
    assert not any("@someone" in e for e in errors)


def test_url_path_case_matters_but_host_case_does_not():
    assert validate_entries([GOOD, make(url="https://example.com/Manual")]) == []
    assert validate_entries([make(url="https://example.com/manual"), make(url="https://example.com/Manual")]) == []
    assert validate_entries([GOOD, make(url="HTTPS://Example.COM")])


def test_accepts_diagnostic_tools_category():
    assert validate_entries([make(category="診断・ツール")]) == []
