import copy
import hashlib
import json
import unittest

from replay import ROOT, prompt, receipt_source, validate


class PilotTests(unittest.TestCase):
    def setUp(self):
        self.rows = [json.loads(line) for line in (ROOT / "manifest.jsonl").read_text().splitlines()]

    def test_curated_manifest(self):
        validate(self.rows)
        self.assertEqual(len(self.rows), 8)
        self.assertEqual(len({r["family"] for r in self.rows}), 4)

    def test_duplicate_receipt(self):
        with self.assertRaisesRegex(ValueError, "duplicate receipt_id"):
            validate(self.rows + [self.rows[0] | {"key": "new"}])

    def test_family_leak(self):
        rows = copy.deepcopy(self.rows)
        rows[1]["partition"] = "demo_holdout"
        with self.assertRaisesRegex(ValueError, "family crosses partitions"):
            validate(rows)

    def test_cross_family_source_leak(self):
        rows = copy.deepcopy(self.rows)
        rows[2]["source_note"] = rows[0]["source_note"]
        with self.assertRaisesRegex(ValueError, "source note crosses partitions"):
            validate(rows)

    def sample(self):
        source = "abbrev Goal : Prop := (\n  True\n)\ntheorem result : Goal := True.intro\n"
        row = self.rows[0] | {"sha256": hashlib.sha256(source.encode()).hexdigest()}
        obj = dict(id=row["receipt_id"], author=row["byline"], sourceNote=row["source_note"],
                   compiler=row["compiler"], sourceHash=row["sha256"], status="verified_lean",
                   imports=[], axioms=row["axioms"], statement="True", source=source)
        return row, obj

    def test_changed_source(self):
        row, obj = self.sample()
        self.assertEqual(receipt_source(row, obj), obj["source"].encode())
        with self.assertRaisesRegex(ValueError, "source digest mismatch"):
            receipt_source(row, obj | {"source": obj["source"] + " "})

    def test_changed_statement(self):
        row, obj = self.sample()
        with self.assertRaisesRegex(ValueError, "statement does not match"):
            receipt_source(row, obj | {"statement": "False"})

    def test_prompt_excludes_answers_and_links(self):
        row, obj = self.sample()
        self.assertEqual(set(prompt(row, obj)), {
            "key", "family", "partition", "kind", "question", "assumptions", "statement", "compiler"
        })


if __name__ == "__main__":
    unittest.main()
