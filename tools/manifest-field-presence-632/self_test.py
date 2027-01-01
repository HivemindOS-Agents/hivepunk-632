"""Embedded-string self-test; no external files needed. Run: python self_test.py"""
import sys

import manifest_check

YAML_COMPLETE = "name: my-agent\nversion: 1.0.0\ntools: [memory.read, search.query]\ncapabilities:\n  - summarise\n  - translate\nboundaries:\n  - no payments\nowner: alice\n"
YAML_MISSING = "name: partial\ntools: []\ncapabilities:\n  - summarise\n"
JSON_COMPLETE = '{"name": "json-agent", "version": "0.1.0", "tools": ["files.read"], "capabilities": ["summarise"], "boundaries": ["read-only"], "owner": "bob"}'
JSON_MISSING = '{"name": "json-agent", "version": "0.1.0", "tools": [], "capabilities": [], "boundaries": [], "owner": ""}'
YAML_NESTED = "name: nested\nversion: 2\ntools:\n  - x\ncapabilities:\n  - y\nboundaries:\n  limit: low\nowner: carol\n"


def run():
    assert manifest_check.REQUIRED_FIELDS == ("name", "version", "tools", "capabilities", "boundaries", "owner")
    assert manifest_check.detect_format(JSON_COMPLETE) == "json"
    assert manifest_check.detect_format(YAML_COMPLETE) == "yaml"
    parsed = manifest_check.parse_yaml_subset(YAML_COMPLETE)
    assert parsed["name"] == "my-agent"
    assert parsed["tools"] == ["memory.read", "search.query"]
    assert parsed["capabilities"] == ["summarise", "translate"]
    report = manifest_check.check_text(YAML_COMPLETE, source="yaml-complete")
    assert report["complete"] is True and report["missing"] == []
    assert all(report["presence"].values())
    report = manifest_check.check_text(YAML_MISSING)
    assert report["complete"] is False
    assert report["missing"] == ["version", "tools", "boundaries", "owner"], report
    report = manifest_check.check_text(JSON_COMPLETE, fmt="json")
    assert report["complete"] is True
    report = manifest_check.check_text(JSON_MISSING, fmt="json")
    assert report["missing"] == ["tools", "capabilities", "boundaries", "owner"], report
    report = manifest_check.check_text(YAML_NESTED)
    assert report["complete"] is True, report
    assert manifest_check.check_presence({}) == {field: False for field in manifest_check.REQUIRED_FIELDS}
    try:
        manifest_check.parse_json_manifest("[1, 2]")
    except ValueError:
        pass
    else:
        raise AssertionError("non-object JSON must raise ValueError")
    try:
        manifest_check.check_text("x", fmt="bogus")
    except ValueError:
        pass
    else:
        raise AssertionError("bad fmt must raise ValueError")
    print("self_test passed")


if __name__ == "__main__":
    run()
    sys.exit(0)
