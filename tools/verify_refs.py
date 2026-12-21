"""Resolve the exact DOI identifiers in the current paper bibliography."""

import json
import re
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]


def exact_record(doi):
    url = "https://api.crossref.org/works/" + quote(doi, safe="/")
    request = Request(url, headers={"User-Agent": "LUMENFOLD-reference-check/1.0"})
    for attempt in range(3):
        try:
            with urlopen(request, timeout=15) as response:
                return json.load(response)["message"]
        except HTTPError as exc:
            if exc.code != 429 or attempt == 2:
                raise
            time.sleep(2 ** (attempt + 1))


def main():
    bibliography = (ROOT / "docs/paper/refs.bib").read_text(encoding="utf-8")
    entries = re.split(r"(?m)^@\w+\{([^,]+),", bibliography)
    checked, failed = {}, []
    for key, entry in zip(entries[1::2], entries[2::2]):
        match = re.search(r"\bdoi\s*=\s*\{([^}]+)\}", entry)
        if not match:
            continue
        doi = match[1]
        try:
            record = exact_record(doi)
        except (URLError, TimeoutError) as exc:
            failed.append(key)
            print(f"{key}: {doi} | {exc}")
            continue
        checked[key] = {
            "doi": doi,
            "title": next(iter(record.get("title", [])), ""),
            "authors": [
                " ".join(a.get(part, "") for part in ("given", "family")).strip()
                for a in record.get("author", [])
            ],
            "year": record.get("issued", {}).get("date-parts", [[None]])[0][0],
        }
        print(f"{key}: {doi} | {ascii(checked[key]['title'])}")
    cache = ROOT / "out/research/refs_verified.json"
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps(checked, indent=2) + "\n", encoding="utf-8")
    print(f"{len(checked)} of {len(checked) + len(failed)} DOI records resolved")
    return int(bool(failed) or not checked)


if __name__ == "__main__":
    raise SystemExit(main())
