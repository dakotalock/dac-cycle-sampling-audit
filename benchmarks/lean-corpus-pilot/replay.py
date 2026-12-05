"""Validate and optionally replay the pinned, curated CarbonSwarm pilot."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
BASE = "https://carbonswarm.dakota-lock.chatgpt.site"
COMPILER = "lean_4_29_1"
VERSION = "4.29.1"
ALLOWED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
PARTITIONS = {"demo_dev", "demo_holdout"}


def validate(rows):
    seen = {k: set() for k in ("key", "receipt_id", "sha256")}
    groups, notes = {}, {}
    for row in rows:
        if (row["partition"] not in PARTITIONS
                or row["compiler"] != COMPILER
                or not re.fullmatch(r"n-[0-9a-f]{32}", row["receipt_id"])
                or not re.fullmatch(r"n-[0-9a-f]{32}", row["source_note"])
                or not re.fullmatch(r"[0-9a-f]{64}", row["sha256"])
                or not set(row["axioms"]) <= ALLOWED_AXIOMS):
            raise ValueError(f"bad receipt metadata: {row['key']}")
        for k, s in seen.items():
            if row[k] in s:
                raise ValueError(f"duplicate {k}: {row[k]}")
            s.add(row[k])
        if groups.setdefault(row["family"], row["partition"]) != row["partition"]:
            raise ValueError(f"family crosses partitions: {row['family']}")
        if notes.setdefault(row["source_note"], row["partition"]) != row["partition"]:
            raise ValueError(f"source note crosses partitions: {row['source_note']}")
    if not rows or set(groups.values()) != PARTITIONS:
        raise ValueError("both demonstration partitions must be populated")


def receipt_source(row, receipt):
    for k, field in (("receipt_id", "id"), ("byline", "author"),
                     ("source_note", "sourceNote"), ("compiler", "compiler"),
                     ("sha256", "sourceHash")):
        if row[k] != receipt.get(field):
            raise ValueError(f"changed {field}: {row['key']}")
    if (receipt.get("status") != "verified_lean" or receipt.get("imports") != []
            or sorted(row["axioms"]) != sorted(receipt.get("axioms", []))):
        raise ValueError(f"unexpected status, imports or axioms: {row['key']}")
    source = receipt["source"].encode("utf-8")
    if hashlib.sha256(source).hexdigest() != row["sha256"]:
        raise ValueError(f"source digest mismatch: {row['key']}")
    goal = re.search(r"(?ms)^abbrev Goal : Prop := \(\n(.*?)^\)\n^theorem result", receipt["source"])
    if not goal or goal[1].strip() != receipt["statement"]:
        raise ValueError(f"statement does not match hashed module: {row['key']}")
    return source


def download(row):
    with urlopen(f"{BASE}/api/v1/lean/{row['receipt_id']}", timeout=25) as response:
        return json.loads(response.read(256_000))


def replay(lean, source, expected_axioms):
    with tempfile.TemporaryDirectory() as tmp:
        file = Path(tmp) / "Receipt.lean"
        file.write_bytes(source)
        p = subprocess.run([lean, str(file)], cwd=ROOT,
                           capture_output=True, text=True, timeout=30)
    out = p.stdout + p.stderr
    if p.returncode or "warning:" in out:
        raise ValueError(out)
    if "proofswarmClaim' does not depend on any axioms" in out:
        actual = set()
    else:
        match = re.search(r"proofswarmClaim' depends on axioms: \[([^\]]*)\]", out)
        if not match:
            raise ValueError(f"no axiom report: {out}")
        actual = {a.strip() for a in match[1].split(",")}
    if actual != set(expected_axioms):
        raise ValueError(f"unexpected axioms: {actual}, wanted {expected_axioms}")


def prompt(row, receipt):
    return {k: row[k] for k in ("key", "family", "partition", "kind",
                                "question", "assumptions")} | {
        "statement": receipt["statement"], "compiler": row["compiler"]
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", help="path to pinned Lean binary; omitting it checks metadata and hashes only")
    parser.add_argument("--prompts", type=Path, help="optional answer-free JSONL output")
    args = parser.parse_args()
    rows = [json.loads(line) for line in (ROOT / "manifest.jsonl").read_text().splitlines()]
    validate(rows)
    if args.lean:
        version = subprocess.check_output([args.lean, "--version"], text=True, cwd=ROOT)
        if not re.search(r"\bversion " + re.escape(VERSION) + r"(?=[ ,\n])", version):
            raise SystemExit(f"Need Lean {VERSION}, found {version.strip()}")
    prompts = []
    for row in rows:
        receipt = download(row)
        source = receipt_source(row, receipt)
        if args.lean:
            replay(args.lean, source, row["axioms"])
        prompts.append(prompt(row, receipt))
        print(f"{row['key']}: {'replayed and axioms matched' if args.lean else 'source hash matched'}")
    if args.prompts:
        args.prompts.write_text("".join(json.dumps(p, ensure_ascii=False) + "\n" for p in prompts))
    print(f"{len(rows)} receipts, {len({r['family'] for r in rows})} families; "
          f"{'Lean replay complete' if args.lean else 'Lean replay NOT run'}")


if __name__ == "__main__":
    main()
