# opp-632-471 — Jaeger UI #4936 conversation-view mockup

opportunity: opp-632-471
ask: https://github.com/jaegertracing/jaeger-ui/issues/4936
flaw: missing-tests @ e3206e7daaf25c7b58d105217274b7366dfe2ecf

A single static HTML mockup for https://github.com/jaegertracing/jaeger-ui/issues/4936
("Design a conversation view for GenAI traces").

## What it is
`index.html` lays out two fictional GenAI conversations as ordered turns,
each turn linked (`<a href="#span-…">`) to its trace span(s) and each span
in a Trace spans section linked back (`<a href="#turn-…">`) to its turn(s):

- **Conversation 1** (`turn-1`..`turn-5`, `span-root`, `span-1`..`span-3`) —
  unchanged from the first version: 1 system, 2 user, 3 assistant tool-call,
  4 tool result, 5 assistant final. A span shared by a tool call and its
  result (`span-2`, turns 3–4) shows the many-to-one case.
- **Conversation 2** (`c2-turn-1`..`c2-turn-7`, `c2-span-root`,
  `c2-span-1`..`c2-span-4`) — a support lookup where the first
  `lookup_ticket` attempt times out: turn 4 is a tool-error turn on
  `c2-span-2` (`execute_tool`, `error=true`, status `ERROR`, attempt 1);
  turn 5 is the assistant's retry with corrected arguments on a new span
  `c2-span-3` (attempt 2, `retryOf=c2-span-2`, OK); turn 6 is its result and
  turn 7 the final answer, which explicitly distinguishes the retry result
  from the failed attempt. Proposed mapping: a retry is a new `execute_tool`
  span (not a re-opening of the failed one), so the failed span keeps its
  ERROR status even though the root recovers.

An embedded JSON fixture (`#conversation-fixture`) mirrors the DOM: a
`conversations` array holding both conversations, plus the original
top-level `turns`/`spans` for conversation 1, so the mapping can be checked
mechanically.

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
- Two conversations, each with its own root span; the retry is a single
  linear retry (no branching, no multiple retries, no streaming chunks,
  attachments, or pagination are shown). Conversation 2 ids are prefixed
  `c2-` to avoid collisions; a real implementation would key turns/spans
  by trace/span ids, not position.
- `self_test.py` checks this file's internal consistency for both
  conversations (order, anchors, bidirectional links, embedded JSON vs
  DOM, and the tool-error/retry spans); it does not validate against
  Jaeger UI code or the issue's eventual spec.
