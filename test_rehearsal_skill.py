"""Acceptance for repository-scoped synthetic decision rehearsal Skill."""

import hashlib
import json
from pathlib import Path
import re
import runpy
import subprocess
import sys
import tempfile
from unittest import TestCase

ROOT = Path(__file__).resolve().parent
SKILL = ROOT / ".agents/skills/secondlook-decision-rehearsal"
RUNNER = SKILL / "scripts/replay.py"
MANIFEST = json.loads((SKILL / "references/fixtures.json").read_text(encoding="utf-8"))


class RehearsalSkill(TestCase):
    def test_packaging_and_references(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        metadata = text.split("---", 2)[1]
        self.assertIn("name: secondlook-decision-rehearsal", metadata)
        self.assertRegex(metadata, r"description: [^\n]+")
        self.assertTrue(RUNNER.is_file())
        for file in (SKILL / "SKILL.md", SKILL / "references/rehearsal.md"):
            for ref in re.findall(r"\]\(([^)]+)\)", file.read_text(encoding="utf-8")):
                path = (file.parent / ref.split("#")[0]).resolve()
                self.assertTrue(path.is_relative_to(ROOT) and path.is_file(), ref)
        self.assertEqual(len(MANIFEST), 7)
        self.assertEqual(
            {x["file"] for x in MANIFEST.values()},
            {p.name for p in (ROOT / "examples").glob("*.json")},
        )
        for spec in MANIFEST.values():
            p = ROOT / "examples" / spec["file"]
            self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(), spec["sha256"])

    def test_cli_exact_parity_and_meaning(self):
        for key, info in MANIFEST.items():
            with self.subTest(fixture=key):
                reference = subprocess.check_output(
                    [sys.executable, "app.py", "examples/" + info["file"]],
                    cwd=ROOT,
                    timeout=20,
                )
                output = subprocess.check_output(
                    [sys.executable, str(RUNNER), key], cwd=ROOT, timeout=20
                )
                self.assertLess(len(output), 128 * 1024)
                actual = json.loads(output)
                self.assertEqual(actual, json.loads(reference))
                self.assertEqual(actual["tool"], "SecondLook")
                self.assertEqual(actual["release"], "1.0.1")
                if key == "paired-decisions":
                    self.assertEqual(actual["phase"], "debrief")
                    self.assertEqual(
                        actual["metrics"],
                        {
                            "Completed pairs": 6,
                            "Changed": 4,
                            "Toward cue": 3,
                            "New close": 1,
                        },
                    )
                    self.assertEqual(actual["totals"]["eligible"], 4)
                    self.assertEqual(actual["totals"]["toward_percent"], 75)
                    self.assertEqual(actual["totals"]["away"], 1)
                    self.assertEqual(actual["totals"]["dropped"], 4)
                    self.assertEqual(actual["totals"]["added"], 8)
                    self.assertEqual(actual["totals"]["mean_delta"], 8.5)
                    self.assertEqual(actual["groups"]["A"]["toward_percent"], 50)
                    self.assertEqual(actual["groups"]["B"]["toward_percent"], 100)
                    self.assertEqual(
                        sum(sum(row.values()) for row in actual["matrix"].values()), 6
                    )
                    # A changed choice can move away from a cue, and an unchanged one can remain eligible.
                    self.assertTrue(
                        any(
                            p["changed"] and p["away"] and not p["toward"]
                            for p in actual["pairs"]
                        )
                    )
                    self.assertTrue(
                        any(
                            not p["changed"] and p["eligible"] and not p["toward"]
                            for p in actual["pairs"]
                        )
                    )
                    self.assertTrue(
                        any(
                            not p["changed"] and not p["eligible"]
                            for p in actual["pairs"]
                        )
                    )
                else:
                    self.assertEqual(actual["phase"], "blind")
                    self.assertEqual(
                        actual["metrics"],
                        {
                            "Completed pairs": 0,
                            "Changed": 0,
                            "Toward cue": 0,
                            "New close": 0,
                        },
                    )
                    self.assertIsNone(actual["cue"])
                    self.assertEqual(actual["displayed_cues"], [])
                    self.assertEqual(actual["pairs"], [])
                    self.assertIsNone(actual["totals"]["toward_percent"])
                    self.assertIsNone(actual["totals"]["mean_delta"])

    def test_reject_arbitrary_paths_and_tampered_fixture(self):
        for name in (
            "../../private.json",
            "https://example.invalid",
            "examples/01 Paired decisions.json",
            "unknown",
        ):
            result = subprocess.run(
                [sys.executable, str(RUNNER), name],
                cwd=ROOT,
                capture_output=True,
                timeout=10,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, b"")
        check = runpy.run_path(str(RUNNER))["fixture_file"]
        with tempfile.TemporaryDirectory() as temp:
            repo = Path(temp).resolve()
            (repo / "examples").mkdir()
            p = repo / "examples" / MANIFEST["paired-decisions"]["file"]
            p.write_bytes((ROOT / "examples" / p.name).read_bytes() + b"\n")
            with self.assertRaisesRegex(ValueError, "integrity"):
                check(repo, "paired-decisions")
