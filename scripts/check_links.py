import http.client
import os
import ssl
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from build_readme import cell
from sites import load

BLOCKED = {401, 403, 405, 406, 429, 503}
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,*/*;q=0.8",
    "Accept-Language": "ja,en;q=0.8",
}


def fetch(url, timeout=30):
    request = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception as e:
        return e


UNREACHABLE_BY_BOT = (TimeoutError, ConnectionResetError, ConnectionAbortedError, http.client.RemoteDisconnected, ssl.SSLError)


def root_cause(error):
    if isinstance(error, urllib.error.URLError) and isinstance(error.reason, BaseException):
        return error.reason
    return error


def classify(result):
    if isinstance(result, BaseException):
        return "blocked" if isinstance(root_cause(result), UNREACHABLE_BY_BOT) else "broken"
    if result < 400:
        return "ok"
    if result in BLOCKED:
        return "blocked"
    return "broken"


def check_one(entry, fetch, retry_wait=0):
    result = fetch(entry["url"])
    if classify(result) == "broken":
        time.sleep(retry_wait)
        result = fetch(entry["url"])
    return entry, result, classify(result)


def check_all(entries, fetch, workers=8, retry_wait=0):
    with ThreadPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(lambda e: check_one(e, fetch, retry_wait), entries))


def reason(result):
    if isinstance(result, BaseException):
        cause = root_cause(result)
        detail = " ".join(str(cause).split())[:120]
        return f"接続できない（{type(cause).__name__}: {detail}）" if detail else f"接続できない（{type(cause).__name__}）"
    return f"HTTP {result}"


def report(results):
    broken = [(e, r) for e, r, v in results if v == "broken"]
    if not broken:
        return ""
    lines = [f"リンク切れの疑いが {len(broken)} 件あります。", ""]
    lines += [f"- [{cell(e['name'])}]({e['url']})：{reason(r)}" for e, r in broken]
    return "\n".join(lines) + "\n"


def main():
    results = check_all(load(), fetch, retry_wait=10)
    blocked = sum(1 for _, _, v in results if v == "blocked")
    text = report(results)
    print(f"確かめた：{len(results)} 件（ボット対策などで確かめられなかったもの {blocked} 件）")
    if not text:
        print("リンク切れはありません")
        return 0
    print(text)
    report_file = os.environ.get("REPORT_FILE")
    if report_file:
        Path(report_file).write_text(text, encoding="utf-8")
    return 1


if __name__ == "__main__":
    sys.exit(main())
