import sys
import unicodedata
from urllib.parse import urlsplit

from sites import CATEGORIES, KEYS, LABELS, PRICES, README, REGIONS, load, url_key

MAX_LEN = {"name": 60, "description": 80}
BAD_URL_CHARS = set(" \t\r\n<>\"'`()[]\\")


def check_url(url):
    if not url.startswith("https://"):
        return "URL は https:// で始めてください"
    if any(c in BAD_URL_CHARS for c in url):
        return "URL に空白や < > ( ) [ ] などの使えない文字が入っています"
    if not urlsplit(url).hostname:
        return "URL にドメインがありません"
    return None


def validate_entry(entry):
    errors = []
    missing = [k for k in KEYS if not str(entry.get(k) or "").strip()]
    errors += [f"{LABELS[k]} が空です" for k in missing]
    unknown = sorted(set(entry) - set(KEYS))
    errors += [f"知らない項目があります：{k}" for k in unknown]
    if missing:
        return errors
    for key in KEYS:
        if any(unicodedata.category(c) in ("Cc", "Cf") for c in str(entry[key])):
            errors.append(f"{LABELS[key]} に制御文字や見えない文字が入っています")
    for key, limit in MAX_LEN.items():
        if len(entry[key]) > limit:
            errors.append(f"{LABELS[key]} は {limit} 字以内にしてください（今は {len(entry[key])} 字）")
    for key, allowed in [("category", CATEGORIES), ("price", PRICES), ("region", REGIONS)]:
        if entry[key] not in allowed:
            errors.append(f"{LABELS[key]} は {'／'.join(allowed)} のどれかにしてください")
    url_error = check_url(entry["url"])
    if url_error:
        errors.append(url_error)
    return errors


def validate_entries(entries):
    errors = []
    seen = {}
    for entry in entries:
        name = entry.get("name") or "(名前なし)"
        errors += [f"{name}：{e}" for e in validate_entry(entry)]
        key = url_key(str(entry.get("url") or ""))
        if key and key in seen:
            errors.append(f"{name}：この URL はすでに載っています（{seen[key]}）")
        seen.setdefault(key, name)
    return errors


def main():
    from build_readme import build

    entries = load()
    errors = validate_entries(entries)
    if README.read_text(encoding="utf-8") != build(entries):
        errors.append("README.md が data/sites.yml と食い違っています。python scripts/build_readme.py を実行してください")
    for e in errors:
        print(e)
    if errors:
        return 1
    print(f"OK：{len(entries)} 件")
    return 0


if __name__ == "__main__":
    sys.exit(main())
