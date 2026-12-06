from pathlib import Path

import yaml

from sites import CATEGORIES, LABELS, PRICES, REGIONS

FORM = Path(__file__).resolve().parent.parent / ".github" / "ISSUE_TEMPLATE" / "add-site.yml"


def fields():
    body = yaml.safe_load(FORM.read_text(encoding="utf-8"))["body"]
    return {f["id"]: f for f in body if f.get("id")}


def test_form_labels_match_parser_labels():
    assert {k: f["attributes"]["label"] for k, f in fields().items()} == LABELS


def test_form_dropdowns_match_allowed_values():
    f = fields()
    assert f["category"]["attributes"]["options"] == CATEGORIES
    assert f["price"]["attributes"]["options"] == PRICES
    assert f["region"]["attributes"]["options"] == REGIONS
