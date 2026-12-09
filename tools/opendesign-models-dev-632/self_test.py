#!/usr/bin/env python3
"""Self-test for validate_provider (stdlib only, no network, no args).
Run: python3 self_test.py — exits 0 only if every check passes.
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


def capture(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = vp.main(argv)
    return code, out.getvalue(), err.getvalue()


def good(**over):
    base = {"id": "open-design", "name": "OpenDesign",
            "api": "https://api.example.com/v1",
            "env": ["OPENDESIGN_API_KEY"],
            "models": {"m-one": {"id": "m-one", "name": "Model One"}}}
    base.update(over)
    return base


def t_valid():
    assert vp.validate_provider(good()) == ([], []), vp.validate_provider(good())
    assert vp.validate_provider(good(env="OPENDESIGN_API_KEY")) == ([], [])
    assert vp.validate_provider(good(models=["m-one", {"id": "m-two", "name": "Two"}])) == ([], [])
    fx = json.loads((BASE / "fixtures.json").read_text(encoding="utf-8"))
    for key in ("draft", "good"):
        assert vp.validate_provider(fx[key]) == ([], []), (key, vp.validate_provider(fx[key]))


def t_missing():
    errors, _ = vp.validate_provider({})
    assert set(errors) == {"id: missing required field", "name: missing required field",
                           "api: missing required field", "env: missing required field (auth env var name)",
                           "models: missing required field"}, errors
    fx = json.loads((BASE / "fixtures.json").read_text(encoding="utf-8"))
    errors, _ = vp.validate_provider(fx["missing"])
    assert len(errors) == 4 and all("missing" in e for e in errors), errors
    errors, _ = vp.validate_provider([1, 2])
    assert errors == ["root: provider entry must be a JSON object"], errors
    errors, _ = vp.validate_provider(good(models=[{"name": "No Id"}]))
    assert any("models[0].id: missing" in e for e in errors), errors


def t_invalid_fields():
    fx = json.loads((BASE / "fixtures.json").read_text(encoding="utf-8"))
    errors, _ = vp.validate_provider(fx["bad"])
    assert len(errors) == 5, errors
    joined = " ".join(errors)
    for token in ("id:", "name:", "api:", "env:", "models:"):
        assert token in joined, errors
    cases = [
        (good(id="OpenDesign"), "id:"), (good(id="-bad"), "id:"), (good(id=3), "id:"),
        (good(name="  "), "name:"), (good(name=1), "name:"),
        (good(api="api.example.com/v1"), "api:"), (good(api="ftp://x.com/v1"), "api:"),
        (good(api="https://"), "api:"), (good(api="https://a b.com"), "api:"),
        (good(api="https://x.com/v1?k=1"), "api:"),
        (good(env=[]), "env:"), (good(env=["lower"], ), "env:"),
        (good(env=["A_KEY", "A_KEY"]), "duplicate"), (good(env=3), "env:"),
        (good(models={}), "at least one"), (good(models=[]), "at least one"),
        (good(models="m-one"), "models:"),
        (good(models=["m-one", "m-one"]), "duplicate"),
        (good(models={"m-one": {"id": "other"}}), "does not match"),
        (good(models={"Bad Id": {"name": "X"}}), "invalid model id"),
        (good(models={"m-one": {"tool_call": "yes"}}), "tool_call"),
        (good(models={"m-one": {"cost": 1}}), "cost"),
    ]
    for data, token in cases:
        errors, _ = vp.validate_provider(data)
        assert any(token in e for e in errors), (token, data, errors)


def t_warnings_and_urls():
    errors, warnings = vp.validate_provider(good(extra_field=1))
    assert errors == [] and any("extra_field" in w for w in warnings), (errors, warnings)
    errors, warnings = vp.validate_provider(good(api="http://api.example.com/v1"))
    assert errors == [] and any("plain http" in w for w in warnings), (errors, warnings)
    assert vp._is_url("https://api.example.com/v1")
    assert vp._is_url("http://localhost:8080/v1")
    assert not vp._is_url("https://nodot")
    assert not vp._is_url("")
    assert not vp._is_url(None)


def t_cli():
    with tempfile.TemporaryDirectory(prefix="vp-tmp-") as tmp:
        root = Path(tmp)
        fx = json.loads((BASE / "fixtures.json").read_text(encoding="utf-8"))
        cases = [("draft", 0), ("good", 0), ("bad", 1), ("missing", 1)]
        for key, expected in cases:
            p = root / (key + ".json"); p.write_text(json.dumps(fx[key]), encoding="utf-8")
            code, out, _ = capture([str(p)])
            assert code == expected, (key, code, out)
            code, out, _ = capture([str(p), "--json"])
            obj = json.loads(out)
            assert code == expected and set(obj) == {"file", "valid", "errors", "warnings"}, (key, obj)
            assert obj["valid"] == (expected == 0), obj
        # --strict turns a warning into exit 1; warning alone otherwise passes
        p = root / "warn.json"; p.write_text(json.dumps(good(bogus=1)), encoding="utf-8")
        assert capture([str(p)])[0] == 0
        assert capture([str(p), "--strict"])[0] == 1
        # text output mentions each missing field
        code, out, _ = capture([str(root / "missing.json")])
        for field in ("name", "api", "env", "models"):
            assert ("ERROR %s: missing" % field) in out, out
        # usage / IO / parse errors -> 2
        assert capture([])[0] == 2
        assert capture([str(root / "draft.json"), "extra"])[0] == 2
        assert capture([str(root / "draft.json"), "--bogus"])[0] == 2
        assert capture([str(root / "nope.json")])[0] == 2
        bad_json = root / "badjson.json"; bad_json.write_text("{nope", encoding="utf-8")
        assert capture([str(bad_json)])[0] == 2


def t_readme_and_no_network():
    text = (BASE / "README.md").read_text(encoding="utf-8")
    assert text.startswith("# opendesign-models-dev-632"), text[:80]
    for token in ("UNTESTED", "python3 self_test.py", "validate_provider.py", "Exit codes", "--strict", "fixtures.json", "placeholder"):
        assert token in text, token
    banned = ["url" + "lib", "requ" + "ests", "sock" + "et", "ht" + "tp.client"]
    for fname in ("validate_provider.py", "self_test.py"):
        src = (BASE / fname).read_text(encoding="utf-8")
        for bad in banned:
            assert bad not in src, (fname, bad)


TESTS = [t_valid, t_missing, t_invalid_fields, t_warnings_and_urls, t_cli, t_readme_and_no_network]


def main():
    failed = 0
    for t in TESTS:
        try:
            t(); print("PASS " + t.__name__.replace("t_", "", 1))
        except Exception as exc:
            failed += 1; print("FAIL %s: %r" % (t.__name__, exc))
    print("self_test: %d check(s), %d failed" % (len(TESTS), failed))
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
