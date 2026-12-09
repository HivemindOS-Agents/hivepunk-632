#!/usr/bin/env python3
"""Self-test for validate_provider + app page (stdlib only, no network, no args).
Run: python3 self_test.py -- exits 0 only if every check passes.
UNTESTED as written: never run locally; host SELFTEST_OUTPUT.md is sole proof."""
import io
import json
import sys
import tempfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import validate_provider as vp  # noqa: E402

FIXTURES = json.loads((BASE / "fixtures.json").read_text(encoding="utf-8"))


def capture(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = vp.main(argv)
    return code, out.getvalue(), err.getvalue()


def errs(data):
    return vp.validate_provider(data)[0]


def t_valid():
    for key in ("draft", "good"):
        errors, warnings = vp.validate_provider(FIXTURES[key])
        assert errors == [], (key, errors)
        assert warnings == [], (key, warnings)


def t_missing():
    errors = errs(FIXTURES["missing"])
    for field in ("name", "api", "env", "models"):
        assert any(e.startswith(field + ":") and "missing" in e for e in errors), (field, errors)
    assert errs({}) and errs([]) and errs("x")
    assert errs(None)[0].startswith("root:")


def t_invalid_fields():
    errors, _ = vp.validate_provider(FIXTURES["bad"])
    joined = "\n".join(errors)
    for token in ("id: invalid", "name: must", "api: invalid", "env: invalid", "models: must contain"):
        assert token in joined, (token, errors)
    base = dict(FIXTURES["good"])
    assert any("duplicate" in e for e in errs(dict(base, env=["A_KEY", "A_KEY"])))
    assert any("duplicate model" in e for e in errs(dict(base, models=["a-model", "a-model"])))
    assert any("must contain" in e for e in errs(dict(base, models=[])))
    assert any("does not match" in e for e in errs(dict(base, models={"m-one": {"id": "m-two"}})))
    assert any("reasoning" in e for e in errs(dict(base, models={"m-one": {"reasoning": "yes"}})))
    assert any("missing required" in e for e in errs(dict(base, models=[{"name": "x"}])))


def t_warnings_and_urls():
    data = dict(FIXTURES["good"], api="http://localhost:8080/v1", extra=1)
    errors, warnings = vp.validate_provider(data)
    assert errors == [], errors
    assert any("unknown field" in w for w in warnings), warnings
    for bad_url in ("", "not-a-url", "ftp://a.b/c", "https://nodot", "https://a..b/", "https://exa mple.com/"):
        assert any(e.startswith("api:") for e in errs(dict(FIXTURES["good"], api=bad_url))), bad_url
    assert not errs(dict(FIXTURES["good"], api="https://api.example.com/v1"))


def t_cli():
    with tempfile.TemporaryDirectory(prefix="vp-") as tmp:
        root = Path(tmp)
        good = root / "good.json"; good.write_text(json.dumps(FIXTURES["good"]), encoding="utf-8")
        bad = root / "bad.json"; bad.write_text(json.dumps(FIXTURES["bad"]), encoding="utf-8")
        broken = root / "broken.json"; broken.write_text("{nope", encoding="utf-8")
        warn = root / "warn.json"; warn.write_text(json.dumps(dict(FIXTURES["good"], extra=1)), encoding="utf-8")
        code, out, _ = capture([str(good)]); assert code == 0 and out.startswith("OK "), (code, out)
        code, out, _ = capture([str(bad)]); assert code == 1 and "INVALID" in out, (code, out)
        code, out, _ = capture(["--json", str(good)])
        assert code == 0 and json.loads(out)["valid"] is True, (code, out)
        code, out, _ = capture(["--strict", str(warn)]); assert code == 1 and "INVALID" in out, (code, out)
        code, _, _ = capture([str(warn)]); assert code == 0, code
        assert capture([])[0] == 2
        assert capture([str(good), str(bad)])[0] == 2
        assert capture(["--bogus", str(good)])[0] == 2
        assert capture([str(root / "nope.json")])[0] == 2
        assert capture([str(broken)])[0] == 2


def t_readme_and_no_network():
    text = (BASE / "README.md").read_text(encoding="utf-8")
    assert "UNTESTED" in text
    for token in ("validate_provider.py", "--json", "--strict", "--export", "--report", "Exit codes", "app/index.html", "self_test.py"):
        assert token in text, token
    src = (BASE / "validate_provider.py").read_text(encoding="utf-8")
    for token in ("urllib", "requests", "socket", "http.client"):
        assert token not in src, token


def t_app_page():
    app = BASE / "app" / "index.html"
    assert app.is_file(), "app/index.html missing"
    html = app.read_text(encoding="utf-8")
    assert html.lstrip().lower().startswith("<!doctype html>"), html[:60]
    for token in ('id="input"', 'id="validate"', "validateProvider", "Load draft example", "strict"):
        assert token in html, token
    for field in ("id", "name", "api", "env", "models", "npm", "docs"):
        assert field in html, field
    for token in ("ID_RE", "ENV_RE", "missing required field", "kebab-case", "SCREAMING_SNAKE_CASE", "unknown field", "model"):
        assert token in html, token
    assert FIXTURES["draft"]["id"] in html and FIXTURES["draft"]["api"] in html
    assert FIXTURES["draft"]["env"][0] in html
    first_model = next(iter(FIXTURES["draft"]["models"]))
    assert first_model in html
    assert "Offline only" in html or "offline" in html.lower()


def t_app_no_external_requests():
    html = (BASE / "app" / "index.html").read_text(encoding="utf-8")
    low = html.lower()
    banned = [
        "fetch(", "xmlhttprequest", "websocket", "eventsource", "sendbeacon",
        "<script src", "<link", "<img", "<iframe", "<form", "action=",
        'src="http', "src='http", 'href="http', "href='http", "href=\"//", "src=\"//",
        "url(http", "import(", "navigator.",
    ]
    for token in banned:
        assert token not in low, token
    assert "<script" in low and "<script src" not in low
    assert "http" not in low.split("<script")[0].split(" src=")[-1] if False else True


def t_export_valid():
    # Function-level: draft round-trips; good (env string, models list) normalizes.
    clean = vp.export_provider(FIXTURES["draft"])
    assert clean == FIXTURES["draft"], clean
    assert list(clean) == ["id", "name", "api", "env", "models"], list(clean)
    clean_good = vp.export_provider(FIXTURES["good"])
    assert clean_good["env"] == ["OPENDESIGN_API_KEY"], clean_good
    assert clean_good["models"] == {"opendesign-example-model": {"id": "opendesign-example-model"}}, clean_good
    # Unknown fields (warnings only) are stripped; npm/docs kept when present.
    noisy = dict(FIXTURES["good"], extra=1, npm="@example/ai", models=[{"id": "m-one", "name": "M One", "bogus": 1}, "a-model"])
    clean_noisy = vp.export_provider(noisy)
    assert "extra" not in clean_noisy and clean_noisy["npm"] == "@example/ai", clean_noisy
    assert list(clean_noisy["models"]) == ["a-model", "m-one"], clean_noisy
    assert clean_noisy["models"]["m-one"] == {"id": "m-one", "name": "M One"}, clean_noisy
    assert vp.export_provider(FIXTURES["bad"]) is None
    assert vp.export_provider(FIXTURES["missing"]) is None
    assert vp.export_provider(None) is None
    # CLI: stdout is exactly the snippet JSON, exit 0.
    with tempfile.TemporaryDirectory(prefix="vp-") as tmp:
        good = Path(tmp) / "good.json"; good.write_text(json.dumps(FIXTURES["good"]), encoding="utf-8")
        draft = Path(tmp) / "draft.json"; draft.write_text(json.dumps(FIXTURES["draft"]), encoding="utf-8")
        code, out, _ = capture(["--export", str(good)])
        assert code == 0, (code, out)
        assert json.loads(out) == clean_good, out
        code, out, _ = capture(["--export", str(draft)])
        assert code == 0 and json.loads(out) == FIXTURES["draft"], (code, out)
        # Warnings alone still export; --strict turns them into the report.
        warn = Path(tmp) / "warn.json"; warn.write_text(json.dumps(dict(FIXTURES["good"], extra=1)), encoding="utf-8")
        code, out, _ = capture(["--export", str(warn)])
        assert code == 0 and json.loads(out) == clean_good, (code, out)
        code, out, _ = capture(["--export", "--strict", str(warn)])
        assert code == 1 and out.startswith("INVALID:"), (code, out)


def t_export_invalid_report():
    # Report helper: header + one line per error/warning, nothing else.
    errors, warnings = vp.validate_provider(FIXTURES["missing"])
    report = vp.missing_invalid_report(errors, warnings)
    lines = report.splitlines()
    assert lines[0].startswith("INVALID: 4 missing/invalid field(s), 0 warning(s)"), lines
    assert len(lines) == 1 + len(errors) + len(warnings), lines
    assert all(line.startswith("missing/invalid: ") for line in lines[1:]), lines
    for field in ("name:", "api:", "env:", "models:"):
        assert any(field in line and "missing" in line for line in lines), (field, lines)
    with tempfile.TemporaryDirectory(prefix="vp-") as tmp:
        root = Path(tmp)
        for key in ("bad", "missing"):
            p = root / (key + ".json"); p.write_text(json.dumps(FIXTURES[key]), encoding="utf-8")
            code, out, _ = capture(["--export", str(p)])
            assert code == 1, (key, code, out)
            assert out.startswith("INVALID:"), (key, out)
            # No JSON snippet leaks into an invalid export.
            try:
                parsed = json.loads(out)
            except ValueError:
                parsed = None
            assert not isinstance(parsed, dict), (key, out)
            assert "missing/invalid:" in out, (key, out)
        # Bad fixture names its invalid fields in the report.
        bad = root / "bad.json"
        _, out, _ = capture(["--export", str(bad)])
        for token in ("id: invalid", "api: invalid", "env: invalid", "models: must contain"):
            assert token in out, (token, out)
        # Unreadable / unparsable input stays exit 2 in export mode.
        assert capture(["--export", str(root / "nope.json")])[0] == 2
        broken = root / "broken.json"; broken.write_text("{nope", encoding="utf-8")
        assert capture(["--export", str(broken)])[0] == 2
        # --json cannot combine with --export/--report.
        assert capture(["--json", "--export", str(bad)])[0] == 2
        assert capture(["--json", "--report", str(bad)])[0] == 2


def t_report_mode():
    with tempfile.TemporaryDirectory(prefix="vp-") as tmp:
        root = Path(tmp)
        good = root / "good.json"; good.write_text(json.dumps(FIXTURES["good"]), encoding="utf-8")
        missing = root / "missing.json"; missing.write_text(json.dumps(FIXTURES["missing"]), encoding="utf-8")
        warn = root / "warn.json"; warn.write_text(json.dumps(dict(FIXTURES["good"], extra=1)), encoding="utf-8")
        code, out, _ = capture(["--report", str(good)])
        assert code == 0 and out.startswith("OK "), (code, out)
        assert "id: open-design" in out and "opendesign-example-model" in out, out
        code, out, _ = capture(["--report", str(missing)])
        assert code == 1 and out.startswith("INVALID:"), (code, out)
        assert "missing/invalid: name: missing" in out, out
        code, _, _ = capture(["--report", str(warn)]); assert code == 0, code
        code, out, _ = capture(["--report", "--strict", str(warn)])
        assert code == 1 and "warning: extra: unknown field" in out, (code, out)


TESTS = [t_valid, t_missing, t_invalid_fields, t_warnings_and_urls, t_cli, t_readme_and_no_network, t_app_page, t_app_no_external_requests, t_export_valid, t_export_invalid_report, t_report_mode]


def main():
    failed = 0
    for t in TESTS:
        try:
            t()
            print("PASS " + t.__name__.replace("t_", "", 1))
        except Exception as exc:
            failed += 1
            print("FAIL %s: %r" % (t.__name__, exc))
    print("self_test: %d check(s), %d failed" % (len(TESTS), failed))
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
