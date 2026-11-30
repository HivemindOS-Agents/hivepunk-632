#!/usr/bin/env python3
"""Fetch the public dataset page and its two files, so a human can report them.

THIS IS THE ONLY NETWORK PART AND IT IS UNTESTED. Nothing in this folder's
self-test runs it, and no live page has been fetched with it.

Run from this folder, yourself, when you want the live facts:
  python3 fetch_card.py

It prints the HTTP status and byte count for:
  - the dataset page
  - README.md (resolve URL)
  - data/checklist.csv (resolve URL)
and writes the two file bodies into ./live/ for inspection. If the page or a
file is missing it prints NOT FOUND and says so plainly.

It publishes, posts and uploads nothing. It sends no credentials: it makes plain
GET requests to public URLs and sends no key, token or personal detail.
"""
import sys
import urllib.error
import urllib.request
from pathlib import Path

ACCOUNT = "hivepunk-632-4934c76e"
DATASET = "opendesign-9552-repro-checklist"
BASE = "https://huggingface.co/datasets/%s/%s" % (ACCOUNT, DATASET)
TARGETS = (
    ("dataset page", BASE),
    ("README.md", BASE + "/resolve/main/README.md"),
    ("data/checklist.csv", BASE + "/resolve/main/data/checklist.csv"),
)
LIVE = Path(__file__).resolve().parent / "live"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "hf-dataset-card-check/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as exc:
        return exc.code, b""
    except Exception as exc:  # network down, DNS, TLS, timeout
        return None, ("error: %r" % exc).encode("utf-8")


def main():
    LIVE.mkdir(exist_ok=True)
    for label, url in TARGETS:
        status, body = get(url)
        if status is None:
            print("ERROR %s: %s" % (label, body.decode("utf-8", "replace")))
        elif status == 200:
            print("OK %s: HTTP 200, %d bytes" % (label, len(body)))
        elif status == 404:
            print("NOT FOUND %s: HTTP 404" % label)
        else:
            print("HTTP %s %s" % (status, label))
        if status == 200 and label != "dataset page":
            out = LIVE / label
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(body)
            print("  wrote %s" % out)
    print("")
    print("Next: python3 card_check.py --card live/README.md --csv live/data/checklist.csv")
    print("If the page is NOT FOUND, report plainly that the dataset does not exist.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
