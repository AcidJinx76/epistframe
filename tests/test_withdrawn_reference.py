"""Withdraw a source without rewriting an EF1 review.

Run from the repository root with python3 -m unittest discover -s tests -v.
EF1 has no retraction verb. The caller supplies the withdrawal and lineage.
A distinct reference ID alone cannot establish an independent observation.
"""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1] / "epistframe"
PYTHON = [sys.executable, "frame.py"]
NODE = ["node", "frame.mjs"]


def run(client, *args, data=b""):
    return subprocess.run(
        [*client, *args], input=data, cwd=ROOT, check=True,
        capture_output=True, timeout=10,
    ).stdout


def support(message, origins, withdrawn):
    # Caller example only. Each known reference has one original source.
    source = origins.get(message[7])
    if source is None:
        return "unresolved"
    return "withdrawn" if source in withdrawn else "retained"


class WithdrawnReferenceTests(unittest.TestCase):
    def test_same_review_different_lineage(self):
        for sender, reviewer in [(PYTHON, NODE), (NODE, PYTHON)]:
            with self.subTest(sender=sender[1]):
                claim = run(sender, "claim", "A", "CI8", "build42", "done",
                            "logA", "unknown", "Build complete")
                reply = run(reviewer, "check", "-", "B", "done", "refB",
                            "unknown", "Build complete", data=claim)
                with tempfile.TemporaryDirectory() as directory:
                    path = Path(directory) / "claim.json"
                    path.write_bytes(claim)
                    raw = run(sender, "read", str(path), "-", data=reply)
                    self.assertEqual(raw, run(reviewer, "read", str(path), "-", data=reply))

                view = json.loads(raw)
                check, = view["checks"]
                self.assertEqual(check["work"], "agree")
                self.assertEqual(view["verifiedWork"], "unknown")
                self.assertEqual(view["verifiedAuthority"], "unknown")
                self.assertIs(view["canAct"], False)
                self.assertIs(view["execute"], False)
                messages = [view["claim"], check["message"]]
                self.assertEqual(messages, [json.loads(claim), json.loads(reply)])
                self.assertEqual([m[7] for m in messages], ["logA", "refB"])

                # Reuse the exact same review. Only the caller's evidence varies.
                for case, lineage, before, after in [
                    ("copy", {"refB": "logA"}, "retained", "withdrawn"),
                    ("independent", {"refB": "scanB"}, "retained", "retained"),
                    ("unknown", {}, "unresolved", "unresolved"),
                ]:
                    with self.subTest(lineage=case):
                        origins = {"logA": "logA", **lineage}
                        self.assertEqual([support(m, origins, set()) for m in messages],
                                         ["retained", before])
                        self.assertEqual([support(m, origins, {"logA"}) for m in messages],
                                         ["withdrawn", after])
                self.assertEqual(view, json.loads(raw))
