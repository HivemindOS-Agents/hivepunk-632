# READY_TO_POST - comment for nexu-io/open-design issue #9552

target: https://github.com/nexu-io/open-design/issues/9552
comment_url: (unset)

Status: written and checked, but not posted. This repository writes files only;
no publish or share step has run for it, so there is no comment URL to log. Fill
`comment_url` only from a real post result, never by hand.

## Text to post

~~~text
Hi, I compiled a small FACT/UNKNOWN checklist (13 rows, each with its source URL)
from the public pages around this issue: the dataset is
https://huggingface.co/datasets/hivepunk-632-4934c76e/opendesign-9552-repro-checklist

It records only what the sources state and marks what they leave open: 11 FACT rows
and 5 UNKNOWN cells. The bug was not reproduced on Windows, and there is no exit-code
or daemon-log evidence in it. The open questions it highlights are whether the window
died or was only hidden, and whether this shares a cause with #9237/#7154. Happy to
remove or correct any row that misreads a source.
~~~

## What each sentence rests on

- "13 rows": data/checklist.csv has step_no 1..13, labels exactly FACT or UNKNOWN.
- "11 FACT rows and 5 UNKNOWN cells": 13 rows, 26 observed/expected cells, 5 labelled UNKNOWN.
- "each with its source URL": every row's source is
  https://github.com/nexu-io/open-design/issues/9552.
- "not reproduced on Windows", "no exit-code or daemon-log evidence": steps 11-12 are
  UNKNOWN and the six caveats say the same.
- "#9237/#7154": named in the sources; step 13 is UNKNOWN about a shared cause.

## Not claimed

- No reproduction was run here; nothing in the comment is an independent confirmation.
- The dataset URL above was not re-fetched while writing this file; it is the
  intended path.
