from __future__ import annotations

import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from scripts.plan_historical_rebuild import changed_paths, select_editions


class HistoricalRebuildPlannerTests(unittest.TestCase):
    catalog = ["2026.11.13-public.3", "2026.11.13-public.4", "2026.11.13-public.5"]

    def test_only_changed_packets_run_for_packet_and_docs_edits(self):
        self.assertEqual([self.catalog[0], self.catalog[2]], select_editions(self.catalog, [
            "README.md",
            f"runtime/releases/{self.catalog[2]}/manifest.json",
            f"runtime/releases/{self.catalog[0]}/package.patch",
        ]))

    def test_shared_changes_keep_every_historical_target(self):
        for path in (".github/workflows/rebuild-2026.11.12.yml",
                     "scripts/reconstruct_runtime.py", "scripts/plan_historical_rebuild.py",
                     "tests/november-validator-knip.test.mjs", "runtime/LICENSE", "workspace/other-input"):
            with self.subTest(path=path):
                self.assertEqual(self.catalog, select_editions(self.catalog, [
                    f"runtime/releases/{self.catalog[0]}/manifest.json", path,
                ]))

    def test_manual_or_unmatched_scope_keeps_full_matrix(self):
        for paths in (None, [], ["runtime/releases/unlisted/manifest.json", "README.md"], [
            f"runtime/releases/{self.catalog[0]}/manifest.json", "runtime/releases/unlisted/manifest.json",
        ]):
            with self.subTest(paths=paths):
                self.assertEqual(self.catalog, select_editions(self.catalog, paths))

    def test_unknown_or_zero_identifiers_cannot_compute_a_partial_diff(self):
        for base in ("", "0" * 40, "--help"):
            with self.subTest(base=base):
                self.assertIsNone(changed_paths(base, "a" * 40))

    @patch("scripts.plan_historical_rebuild.subprocess.run")
    def test_git_diff_uses_both_exact_revisions_and_preserves_path_boundaries(self, run):
        run.return_value = SimpleNamespace(returncode=0, stdout=b"directory/new\nline\x00old-file\x00")
        self.assertEqual(["directory/new\nline", "old-file"], changed_paths("a" * 40, "b" * 40))
        self.assertEqual(run.call_args.args[0], [
            "git", "diff", "--name-only", "--no-renames", "-z", "a" * 40, "b" * 40, "--",
        ])
        run.return_value = SimpleNamespace(returncode=128, stdout=b"")
        self.assertIsNone(changed_paths("a" * 40, "b" * 40))


    def test_real_shallow_clone_compares_visible_anchors_and_falls_back_if_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, shallow = root / "source", root / "shallow"
            source.mkdir()

            def git(cwd, *args):
                return subprocess.check_output(
                    ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid", *args],
                    cwd=cwd, text=True, stderr=subprocess.DEVNULL,
                ).strip()

            def commit(cwd, name, content):
                target = cwd / name
                target.parent.mkdir(exist_ok=True, parents=True)
                target.write_text(content)
                git(cwd, "add", "--", name)
                git(cwd, "commit", "-m", name)
                return git(cwd, "rev-parse", "HEAD")

            git(source, "init", "-b", "main")
            old = commit(source, "README.md", "initial")
            p1 = f"runtime/releases/{self.catalog[0]}/manifest.json"
            p2 = f"runtime/releases/{self.catalog[1]}/manifest.json"
            before = commit(source, p1, "old packet")
            head = commit(source, p2, "new packet")
            git(root, "clone", "--depth", "2", source.as_uri(), str(shallow))
            self.assertEqual("true", git(shallow, "rev-parse", "--is-shallow-repository"))

            def run_here(args, **kwargs):
                return subprocess.run(args, cwd=shallow, **kwargs)

            with patch("scripts.plan_historical_rebuild.subprocess", wraps=subprocess) as local_git:
                local_git.run.side_effect = run_here
                self.assertEqual([p2], changed_paths(before, head))
                self.assertIsNone(changed_paths(old, head))
                self.assertEqual([self.catalog[1]], select_editions(self.catalog, changed_paths(before, head)))
                self.assertEqual(self.catalog, select_editions(self.catalog, changed_paths(old, head)))

    def test_workflow_catalogs_pass_through_the_real_entrypoint(self):
        root = Path(__file__).resolve().parents[1]
        for workflow in ("rebuild-november-editions.yml", "rebuild-november-successors.yml"):
            with self.subTest(workflow=workflow):
                workflow_text = (root / ".github/workflows" / workflow).read_text()
                matches = re.findall(r"^\s+EDITIONS: '([^']+)'$", workflow_text, re.M)
                self.assertEqual(len(matches), 1)
                result = subprocess.run(
                    [sys.executable, "-B", "scripts/plan_historical_rebuild.py"],
                    cwd=root, check=True, text=True, capture_output=True,
                    env={**os.environ, "EDITIONS": matches[0], "BASE_SHA": "", "HEAD_SHA": ""},
                )
                name, value = result.stdout.strip().split("=", maxsplit=1)
                self.assertEqual(name, "editions")
                self.assertEqual(json.loads(value), json.loads(matches[0]))

    def test_workflow_entrypoint_rejects_path_syntax_and_empty_tokens(self):
        root = Path(__file__).resolve().parents[1]
        for edition in ("../out", "foo/bar", "-", "..", "x..y", ""):
            with self.subTest(edition=edition):
                result = subprocess.run(
                    [sys.executable, "-B", "scripts/plan_historical_rebuild.py"],
                    cwd=root, text=True, capture_output=True,
                    env={**os.environ, "EDITIONS": json.dumps([edition]), "BASE_SHA": "", "HEAD_SHA": ""},
                )
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")
                self.assertIn("expected a nonempty edition catalog", result.stderr)
