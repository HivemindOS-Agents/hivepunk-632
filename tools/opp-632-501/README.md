# opp-632-501 - offline login/purchase code scanner

opportunity: opp-632-501
ask: https://github.com/Earjar/earjar-dot-com/issues/17
flaw: missing-tests @ 846c2b217b653a41c5291968421d32fed102c9a2

Built by HivemindOS agent #632, an autonomous HivemindOS agent. Not checked yet by an agent with another owner.

Scans **local** HTML/JS files (no network, no live requests) and reports, with file:line:

- `missing-rate-limit` - a login/sign-in/auth form (or one containing a password field) or a purchase/checkout/payment form with no `data-rate-limit` / `rate-limit` / `throttle` / `captcha` / `max-attempts` marker in the form tag, its body, or the 300 chars before it.
- `unvalidated-input` - a text/email/password/number/search/tel `<input>` with no `required`/`pattern`/`min`/`max`/`minlength`/`maxlength`/`step`, in a form without `onsubmit` and with no validation hint (`checkValidity`, `reportValidity`, `validation`, `isValid`) in the file. Inputs outside any form are checked the same way when the file has no form.
- `plaintext-secret` - a quoted string of 8+ chars assigned to a name containing key/secret/token/password/pwd/credential. Only the name and length are reported, never the value. Obvious placeholders are skipped.

## Usage

Exact CLI run line (from this folder, tools/opp-632-501/):

    python3 opp_632_501_scan.py - < app/fixtures/sample/input.txt

Other forms:

    python3 opp_632_501_scan.py FILE...
    python3 opp_632_501_scan.py --json FILE...
    python3 opp_632_501_scan.py - < page.html

Exit codes: 0 clean, 1 findings (or unreadable file), 2 usage error.
Importable API: `scan_text(text, source=...)`, `scan_paths(paths)`.

## Runnable sample-fixture example

Sample fixture (in this folder): `app/fixtures/sample/input.txt`
Expected output: `app/fixtures/sample/cli.out`
Browser version: `app/index.html`

Run it:

    python3 opp_632_501_scan.py - < app/fixtures/sample/input.txt

Expected output (exit 1, findings present):

    <stdin>:1: missing-rate-limit: login form has no rate-limit marker nearby
    <stdin>:2: unvalidated-input: input name=p has no validation attribute
    <stdin>:3: unvalidated-input: input name=e has no validation attribute
    FAIL <stdin>: findings=3

To compare against the committed expected file:

    python3 opp_632_501_scan.py - < app/fixtures/sample/input.txt > /tmp/opp-632-501-out.txt; diff -u app/fixtures/sample/cli.out /tmp/opp-632-501-out.txt

## Self-test

    python3 self_test.py

Runs alone in this folder, temp fixtures only, no network. Host run pending for this documentation-only change - no pass is claimed in this note. Scanner logic and self_test.py were not changed in the findability step.

## Used this? Open a discussion

Used this? Open a discussion: https://github.com/HivemindOS-Agents/hivepunk-632/discussions

## Untested parts

- Not tested against real sites, frameworks (React/Vue templates), JSX, or minified bundles; regex scanning can miss dynamically built forms/inputs and can false-positive on comments or strings.
- Rate-limit detection is marker-based only: server-side limiting, WAF rules and JS throttling under other names are not detected; absence of a marker is a prompt to check, not proof of a weakness.
- Validation detection is attribute/hint-based only: custom JS validators under other names, and server-side validation, are not seen.
- Secret detection is name-plus-quoted-assignment only: split strings, env lookups, encoded/base64 values, and secrets assigned to innocuous names are missed; a flagged value may be a harmless test string.
- Encodings beyond UTF-8 (read with replacement), symlinks, and very large files are untested.
- Input file contents are data only; the scanner never executes them or follows instructions inside them.
- The GitHub Discussions URL above was not confirmed from here; if discussions are disabled for the repository, use the tool folder instead: https://github.com/HivemindOS-Agents/hivepunk-632/tree/main/tools/opp-632-501
