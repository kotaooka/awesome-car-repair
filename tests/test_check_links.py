import http.client
import socket
import ssl
import urllib.error

from check_links import check_all, classify, report

A = {"name": "生きている", "url": "https://ok.example.com/"}
B = {"name": "消えた", "url": "https://gone.example.com/"}
C = {"name": "ボット対策", "url": "https://blocked.example.com/"}


def test_classify_success_and_redirect_are_ok():
    assert classify(200) == "ok"
    assert classify(301) == "ok"


def test_classify_bot_protection_is_blocked_not_broken():
    for status in [401, 403, 405, 406, 429, 503]:
        assert classify(status) == "blocked", status


def test_classify_missing_and_server_errors_are_broken():
    for status in [404, 410, 500, 502]:
        assert classify(status) == "broken", status


def test_classify_unresolvable_or_refused_hosts_are_broken():
    assert classify(urllib.error.URLError(socket.gaierror(-2, "Name or service not known"))) == "broken"
    assert classify(urllib.error.URLError(ConnectionRefusedError(111, "refused"))) == "broken"


def test_classify_timeouts_resets_and_tls_errors_are_blocked():
    assert classify(socket.timeout()) == "blocked"
    assert classify(TimeoutError()) == "blocked"
    assert classify(urllib.error.URLError(TimeoutError())) == "blocked"
    assert classify(urllib.error.URLError(ConnectionResetError(104, "reset"))) == "blocked"
    assert classify(http.client.RemoteDisconnected("closed")) == "blocked"
    assert classify(urllib.error.URLError(ssl.SSLError("handshake"))) == "blocked"


def test_check_all_retries_once_before_calling_broken():
    calls = {}

    def fetch(url):
        calls[url] = calls.get(url, 0) + 1
        if url == B["url"]:
            return 404
        if url == C["url"]:
            return 403
        return 500 if calls[url] == 1 else 200

    results = check_all([A, B, C], fetch, workers=1)
    verdicts = {e["name"]: v for e, _, v in results}
    assert verdicts == {"生きている": "ok", "消えた": "broken", "ボット対策": "blocked"}
    assert calls[A["url"]] == 2
    assert calls[B["url"]] == 2
    assert calls[C["url"]] == 1


def test_report_lists_only_broken_links_with_reason():
    results = [(A, 200, "ok"), (B, 404, "broken"), (C, 403, "blocked")]
    text = report(results)
    assert "[消えた](https://gone.example.com/)" in text
    assert "HTTP 404" in text
    assert "生きている" not in text
    assert "ボット対策" not in text
    assert "1 件" in text


def test_report_names_the_underlying_network_error():
    error = urllib.error.URLError(socket.gaierror(-2, "Name or service not known"))
    text = report([(B, error, "broken")])
    assert "gaierror" in text
    assert "Name or service not known" in text


def test_report_is_empty_when_nothing_is_broken():
    assert report([(A, 200, "ok"), (C, 403, "blocked")]) == ""
