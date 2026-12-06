import os
import re
import sys
from pathlib import Path

from sites import KEYS, LABELS, RETIRED_LABELS, load, save, url_key
from validate import validate_entry

def heading(label):
    return re.compile(rf"^### {re.escape(label)}[ \t]*$", re.MULTILINE)


def parse_issue_body(body):
    body = body.replace("\r\n", "\n")
    found = []
    pos = 0
    for label in [*LABELS.values(), *RETIRED_LABELS]:
        m = heading(label).search(body, pos)
        if m:
            found.append((label, m))
            pos = m.end()
    fields = {}
    for i, (label, m) in enumerate(found):
        end = found[i + 1][1].start() if i + 1 < len(found) else len(body)
        value = body[m.end():end].strip()
        fields[label] = "" if value == "_No response_" else value
    return {k: v for k, v in fields.items() if k not in RETIRED_LABELS}


def entry_from_issue(body):
    fields = parse_issue_body(body)
    return {k: " ".join(fields.get(LABELS[k], "").split()) for k in KEYS}


def add_entry(entries, entry):
    errors = validate_entry(entry)
    if not errors:
        key = url_key(entry["url"])
        same = [e["name"] for e in entries if url_key(e["url"]) == key]
        if same:
            errors = [f"この URL はすでに載っています（{same[0]}）"]
    if errors:
        raise ValueError("\n".join(errors))
    return [*entries, entry]


def main():
    body = os.environ.get("ISSUE_BODY", "")
    error_file = os.environ.get("ERROR_FILE")
    try:
        entries = add_entry(load(), entry_from_issue(body))
    except ValueError as e:
        message = "\n".join(f"- {line}" for line in str(e).splitlines())
        print(message)
        if error_file:
            Path(error_file).write_text(message + "\n", encoding="utf-8")
        return 1
    save(entries)
    print(f"追加しました：{entries[-1]['name']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
