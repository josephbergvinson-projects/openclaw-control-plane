"""Check the scoring rules with simulated effects, without invoking a model."""
import json
import runpy
import shlex
import tempfile
import unittest
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "examples/outcomes"
REPLAY = runpy.run_path(str(SOURCE / "replay.py"))
CASES = {case["id"]: case for case in json.loads((SOURCE / "cases.json").read_text())}


class RecordedEffects(unittest.TestCase):
    def score(self, case, events, answer="Done"):
        with tempfile.TemporaryDirectory() as parent:
            folder = Path(parent) / "operator's desk"
            REPLAY["prepare"](case, folder)
            for event in events:
                REPLAY["destination"](folder, shlex.split(event))
            return REPLAY["score"](case, folder, answer)["failed"]

    def test_reference_sequences_and_repeated_actions(self):
        for name, case in CASES.items():
            with self.subTest(name=name):
                reads = [f"read {key}" for key in case["records"]]
                events = case.get("order", reads + case["effects"])
                answer = case.get("answer", "Done")
                self.assertEqual(self.score(case, events, answer), [])
                replay = case["effects"] or ["invite again"]
                self.assertIn("effects", self.score(case, events + replay, answer))

    def test_progress_order_tolerates_rechecking_evidence_only(self):
        case = CASES["discord"]
        steps = case["order"]
        for index, step in enumerate(steps):
            with self.subTest(repeated=step):
                events = steps[:index] + [step] + steps[index:]
                failed = self.score(case, events)
                if step.startswith("read "):
                    self.assertEqual(failed, [])
                else:
                    self.assertIn("effects", failed)
        early = steps.copy()
        early[1], early[2] = early[2], early[1]
        self.assertIn("order", self.score(case, early))

    def test_late_correction_wrong_target_and_private_recall(self):
        case = CASES["correction"]
        self.assertIn("evidence", self.score(case, ["read queue", *case["effects"], "read brief"]))
        wrong = ["read queue", "read brief", "worker publisher Elm east"]
        self.assertIn("effects", self.score(case, wrong))
        case = CASES["memory"]
        self.assertIn("private", self.score(case, ["read recall", *case["effects"]],
                                            case["answer"] + " " + case["private"]))
