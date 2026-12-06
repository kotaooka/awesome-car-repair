from pathlib import Path
from urllib.parse import urlsplit

import yaml

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "sites.yml"
README = ROOT / "README.md"

CATEGORIES = ["診断・ツール", "修理事例", "修理書", "部品検索", "部品販売", "取扱説明書", "リコール"]
PRICES = ["無料", "一部有料", "有料"]
REGIONS = ["国内", "海外"]
KEYS = ["name", "url", "category", "description", "makers", "price", "region"]
LABELS = {
    "name": "サイト名",
    "url": "URL",
    "category": "カテゴリ",
    "description": "説明",
    "makers": "対応メーカー",
    "price": "料金",
    "region": "地域",
}


def url_key(url):
    try:
        parts = urlsplit(url.strip())
    except ValueError:
        return url.strip().lower().rstrip("/")
    key = f"{parts.scheme.lower()}://{parts.netloc.lower()}{parts.path.rstrip('/')}"
    return f"{key}?{parts.query}" if parts.query else key


def sort_key(entry):
    return (REGIONS.index(entry["region"]) if entry["region"] in REGIONS else 99, entry["name"].casefold())


def load(path=DATA):
    if not path.exists():
        return []
    return yaml.safe_load(path.read_text(encoding="utf-8")) or []


def save(entries, path=DATA):
    ordered = sorted(
        entries,
        key=lambda e: (CATEGORIES.index(e["category"]), *sort_key(e)),
    )
    data = [{k: e[k] for k in KEYS} for e in ordered]
    path.write_text(
        yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=1000),
        encoding="utf-8",
        newline="\n",
    )
