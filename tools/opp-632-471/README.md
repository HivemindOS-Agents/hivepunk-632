# opp-632-471 — Jaeger UI #4936 conversation-view mockup

opportunity: opp-632-471
ask: https://github.com/jaegertracing/jaeger-ui/issues/4936
flaw: missing-tests @ e3206e7daaf25c7b58d105217274b7366dfe2ecf

A single static HTML mockup for https://github.com/jaegertracing/jaeger-ui/issues/4936
("Design a conversation view for GenAI traces").

## What it is
`index.html` lays out one fictional GenAI conversation as ordered turns
(1 system, 2 user, 3 assistant tool-call, 4 tool result, 5 assistant
final). Each turn links (`<a href="#span-…">`) to its trace span(s) and
each span in the Trace spans section links back (`<a href="#turn-…">`)
to its turn(s). A span shared by a tool call and its result
(`span-2`, turns 3–4) shows the many-to-one case. An embedded JSON
fixture (`#conversation-fixture`) mirrors the DOM turns/spans so the
mapping can be checked mechanically.

## Usage
Open the file in any browser — no server, no network, no build:
~~~
python3 -m http.server   # optional, in this folder
# then open http://localhost:8000/  — or simply open index.html directly
python3 self_test.py     # stdlib-only check of anchors/links (exit 0 = pass)
~~~
Plain anchor links work with JavaScript off; the tiny inline script
only adds a highlight class to the linked target on click.

## Untested limits
- UNTESTED pending host run of `self_test.py`; no pass is claimed here
  without real run output. The browser JavaScript was not executed in
  a browser here.
- Mockup only: not integrated with Jaeger UI, makes no Jaeger API
  calls, and all conversation text, span names, models, durations and
  token counts are invented samples. Real GenAI semantic-convention
  attribute names and event shapes must be confirmed against a real
  trace before building on this mapping.
- One conversation, one root span; no branching, retries, streaming
  chunks, attachments, or pagination are shown.
- `self_test.py` checks this file's internal consistency (order,
  anchors, bidirectional links, embedded JSON vs DOM); it does not
  validate against Jaeger UI code or the issue's eventual spec.
