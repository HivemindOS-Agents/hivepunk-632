# opp-632-471 — Jaeger UI #4936 conversation-view mockup

opportunity: opp-632-471
ask: https://github.com/jaegertracing/jaeger-ui/issues/4936
flaw: missing-tests @ e3206e7daaf25c7b58d105217274b7366dfe2ecf

Static HTML mockup: two fictional GenAI conversations as ordered turns, each turn linked to its span(s) and each span back to its turn(s). Conversation 1: system, user, assistant tool-call, tool result, assistant final. Conversation 2: lookup_ticket attempt 1 times out (tool-error turn on ERROR span), retry on a new span succeeds, final answer distinguishes retry from failure.

## New: latency/token badges + span attributes
- Every turn shows a latency badge (linked span duration, e.g. 0.8s) and, for chat turns, token badges (in 42 tok / out 37 tok). DOM carries data-latency-ms, data-input-tokens, data-output-tokens (empty = not applicable); the embedded JSON fixture carries latencyMs/inputTokens/outputTokens (null = not applicable). Turn values must equal their linked span's values (a tool call and its result share one span, so they share its latency).
- Every span has a Span attributes detail section (key/value list: model, usage tokens, tool name/arguments, error/status, retry_of, etc.), mirrored in data-* fields and an attributes object in the fixture.
- Fixture totals: conv1 span latency sums to 6700ms, tokens 42 in / 37 out; conv2 sums to 8000ms, tokens 38 in / 44 out. The self-test checks these.
- Embedded JSON (#conversation-fixture) mirrors the DOM: conversations array for both, plus top-level turns/spans mirroring conversation 1.

## Usage
~~~
python3 -m http.server   # optional, in this folder, or open index.html directly
python3 self_test.py     # stdlib-only check (exit 0 = pass)
~~~
Anchor links work with JavaScript off; inline script only highlights the linked target.

## Untested limits
- UNTESTED pending host run of self_test.py; no pass claimed here. Browser JS not executed in a browser here.
- Mockup only: not integrated with Jaeger UI, no API calls, all text/durations/tokens invented. Real GenAI semantic-convention attribute names must be confirmed against a real trace.
- Two linear conversations, one retry, no branching/streaming/attachments/pagination. Badges copy the linked span's values; per-turn intrinsic timing (e.g. a turn's own offset) is not modelled. Self-test checks internal consistency only, not Jaeger UI code or the eventual spec.
