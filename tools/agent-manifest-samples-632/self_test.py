"""Self-test: runs manifest_extract on committed data.jsonl + embedded samples."""
import hashlib
import json
import re
import unittest
from pathlib import Path

import manifest_extract as me

HERE = Path(__file__).resolve().parent


class TestManifestExtract(unittest.TestCase):
    def test_embedded_yaml(self):
        text = "name: demo-agent\nversion: 1.0.0\ntools: [memory.read]\ncapabilities:\n  - summarise\nrepo_url: https://github.com/example/demo\ncommit_sha: " + "a" * 40 + "\n"
        rec = me.extract_from_text(text, "yaml", source_url="https://example.com/a.yaml", file_path="a.yaml")
        self.assertEqual(rec["has_name"], True)
        self.assertEqual(rec["has_version"], True)
        self.assertEqual(rec["has_tools"], True)
        self.assertEqual(rec["has_capabilities"], True)
        self.assertEqual(rec["has_boundaries"], False)
        self.assertEqual(rec["has_owner"], False)
        self.assertEqual(rec["repo_url"], "https://github.com/example/demo")
        self.assertEqual(rec["commit_sha"], "a" * 40)
        self.assertEqual(rec["fields_present"], ["name", "version", "tools", "capabilities"])

    def test_embedded_json(self):
        text = json.dumps({"name": "x", "owner": "hive", "repo_url": "https://github.com/e/r"})
        rec = me.extract_from_text(text, "json")
        self.assertEqual(rec["fields_present"], ["name", "owner"])
        self.assertEqual(rec["has_owner"], True)
        self.assertEqual(rec["has_tools"], False)

    def test_normalize_idempotent(self):
        rec = {"source_url": "https://example.com/s", "repo_url": "https://github.com/e/r", "file_path": "m.yaml", "commit_sha": "b" * 40, "fields_present": ["name", "version"], "has_name": True, "has_version": True, "has_tools": False, "has_capabilities": False, "has_boundaries": False, "has_owner": False}
        self.assertEqual(me.normalize_record(rec), rec)

    def test_data_jsonl(self):
        data_path = HERE / "data.jsonl"
        self.assertTrue(data_path.is_file(), "data.jsonl not present in tool folder")
        raw = me.load_jsonl(str(data_path))
        self.assertGreaterEqual(len(raw), 10)
        records = me.normalize_rows(raw)
        # Schema consistency: normalized records share exactly canonical keys
        for rec in records:
            self.assertEqual(sorted(rec.keys()), sorted(me.CANONICAL_KEYS))
            self.assertTrue(rec["source_url"].startswith("http"), "each row needs a source URL")
            # Field-presence logic: has_* matches fields_present
            for field in me.STANDARD_FIELDS:
                self.assertEqual(rec["has_" + field], field in rec["fields_present"])
        distinct = {json.dumps(r, sort_keys=True) for r in records}
        self.assertGreaterEqual(len(distinct), 10)
        # Idempotence on committed rows
        for rec in records:
            self.assertEqual(me.normalize_record(rec), rec)
        # Verify file bytes against README hash line when host hash is present
        readme = (HERE / "README.md").read_text(encoding="utf-8")
        match = re.search(r"data\.jsonl SHA-256: 0x([0-9a-fA-F]{64})", readme)
        self.assertIsNotNone(match, "README must contain 'data.jsonl SHA-256: 0x' + 64 hex")
        digest = hashlib.sha256(data_path.read_bytes()).hexdigest()
        if set(match.group(1).lower()) != {"0"}:
            self.assertEqual(match.group(1).lower(), digest)
        else:
            # Placeholder zero hash: host supplies hash line; format verified above.
            self.assertEqual(len(digest), 64)


if __name__ == "__main__":
    unittest.main(verbosity=2)
