"""A caller can withdraw evidence without rewriting an EF1 review.

Run from the repository root with python3 -m unittest discover -s tests.
EF1 has no retraction verb. The caller supplies both the withdrawal and the
dependency map. Different reference IDs alone cannot establish independence.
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


class WithdrawnReferenceTests(unittest.TestCase):
    def test_agreement_survives_on_the_wire_while_support_changes(self):
        # The job and its revision stay fixed. A later event withdraws logA.
        # The check either cites a copy of logA or a separate observation.
        for sender, reviewer in [(PYTHON, NODE), (NODE, PYTHON)]:
            claim = run(sender, "claim", "A", "CI8", "build42", "done",
                        "logA", "unknown", "Build complete")
            with tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "claim.json"
                path.write_bytes(claim)
                for ref, expected in [("copyB", []), ("scanB", ["B"]), ("unmapped", [])]:
                    with self.subTest(sender=sender[1], ref=ref):
                        reply = run(reviewer, "check", "-", "B", "done", ref,
                                    "unknown", "Build complete", data=claim)
                        raw = run(sender, "read", str(path), "-", data=reply)
                        self.assertEqual(raw, run(reviewer, "read", str(path), "-", data=reply))
                        view = json.loads(raw)
                        self.assertEqual(view["checks"][0]["work"], "agree")
                        self.assertEqual(view["verifiedWork"], "unknown")
                        self.assertEqual(view["verifiedAuthority"], "unknown")
                        self.assertFalse(view["canAct"])
                        self.assertFalse(view["execute"])
                        messages = [view["claim"], view["checks"][0]["message"]]
                        self.assertEqual(messages, [json.loads(claim), json.loads(reply)])
                        self.assertEqual([m[7] for m in messages], ["logA", ref])

                        # Example caller policy only. Unknown lineage stays unresolved.
                        sources = {"logA": "logA", "copyB": "logA", "scanB": "scanB"}
                        withdrawn = {"logA"}
                        remaining = [m[1] for m in messages
                                     if m[7] in sources and sources[m[7]] not in withdrawn]
                        self.assertEqual(remaining, expected)
