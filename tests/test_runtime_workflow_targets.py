from __future__ import annotations

import importlib.util
from pathlib import Path
import re
import shlex
import subprocess
import tempfile
import unittest

import yaml

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/validate_runtime_targets.py"
SPEC = importlib.util.spec_from_file_location("runtime_workflow_targets", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class RuntimeWorkflowTargetsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.workflow = yaml.safe_load((SCRIPT.parents[1] / ".github/workflows/verify-reference.yml").read_text())
        cls.jobs = cls.workflow["jobs"]

    def test_only_initial_pull_request_runs_share_a_cancellation_group(self):
        self.assertEqual({
            "group": "${{ github.workflow }}-${{ github.run_attempt == 1 && "
                     "github.event.pull_request.number || format('run-{0}', github.run_id) }}",
            "cancel-in-progress": "${{ github.event_name == 'pull_request' && github.run_attempt == 1 }}",
        }, self.workflow["concurrency"])

    def test_blacksmith_runners_preserve_platforms_and_size_jobs_individually(self):
        expected = {
            "reference-checks": ("${{ github.event_name == 'workflow_dispatch' && inputs.verify_apple "
                                 "&& 'blacksmith-6vcpu-macos-26' || 'blacksmith-6vcpu-macos-15' }}"),
            "runtime-checks": "blacksmith-4vcpu-ubuntu-2404",
            "runtime-build": "blacksmith-4vcpu-ubuntu-2404",
            "reconstruct-and-build": "blacksmith-2vcpu-ubuntu-2404",
        }
        self.assertEqual(expected, {name: job["runs-on"] for name, job in self.jobs.items()})
        for job in self.jobs.values():
            self.assertNotIn("matrix", job.get("strategy", {}))

    def test_runner_migration_keeps_read_only_checkout_and_browser_sandbox(self):
        self.assertEqual({"contents": "read"}, self.workflow["permissions"])
        checked_out = []
        for name, job in self.jobs.items():
            self.assertNotIn("permissions", job)
            self.assertFalse(job.get("continue-on-error", False))
            for step in job["steps"]:
                self.assertFalse(step.get("continue-on-error", False))
                self.assertNotIn("--no-sandbox", step.get("run", ""))
                if step.get("uses", "").startswith("actions/checkout@"):
                    self.assertIs(False, step["with"]["persist-credentials"])
                    checked_out.append(name)
        self.assertCountEqual(["reference-checks", "runtime-checks", "runtime-build"], checked_out)

    def test_aggregate_gate_requires_all_three_qualification_jobs(self):
        gate = self.jobs["reconstruct-and-build"]
        self.assertCountEqual(["reference-checks", "runtime-checks", "runtime-build"], gate["needs"])
        self.assertEqual("always()", gate["if"])
        step, = gate["steps"]
        self.assertNotIn("if", step)
        self.assertCountEqual(["${{ needs." + job + ".result }}" for job in gate["needs"]],
                              step["env"].values())
        # Exercise the same exit status the merge gate sees, including skipped dependencies.
        with tempfile.TemporaryDirectory() as directory:
            successful = dict.fromkeys(step["env"], "success")
            for key in successful:
                for status in ("success", "skipped", "failure", "cancelled"):
                    with self.subTest(key=key, status=status):
                        result = subprocess.run(["/bin/bash", "-e", "-c", step["run"]],
                                                cwd=directory, env={**successful, key: status},
                                                timeout=5, capture_output=True)
                        self.assertEqual(status == "success", result.returncode == 0, result.stderr)

    def test_admits_only_native_step_paths_and_keeps_runtime_config_targets(self):
        workflow = '''
      - name: Public preparation
        run: python3 scripts/public-only.py
      - name: Native owner checks
        working-directory: ${{ runner.temp }}/openclaw-reference
        run: |
          node scripts/run-vitest.mjs --config test/vitest/owner.config.ts src/owner.test.ts src/current-view.test.tsx
          python3 "$GITHUB_WORKSPACE/scripts/public-only.py"
      - name: Native companion
        working-directory: ${{ runner.temp }}/openclaw-companion-reference
        run: pnpm test:serial ./scripts/apple.test.ts ui/src/pages/settings.test.tsx
      - name: Another public step
        run: node scripts/another-public.mjs
      - name: Steering owner
        working-directory: ${{ runner.temp }}/openclaw-reference
        run: pnpm test src/queue.test.ts
'''
        self.assertEqual(
            {"scripts/run-vitest.mjs", "test/vitest/owner.config.ts", "src/owner.test.ts",
             "src/current-view.test.tsx", "src/queue.test.ts",
             "scripts/apple.test.ts", "ui/src/pages/settings.test.tsx"},
            MODULE.runtime_targets(workflow),
        )

    def required_commands(self, job, executable, *, step_id=None, directory=None):
        """Read the workflow's direct commands, including line continuations."""
        for step in self.jobs[job]["steps"]:
            if step_id is not None and step.get("id") != step_id:
                continue
            if directory is not None and step.get("working-directory") != directory:
                continue
            if step.get("if", True) is not True or step.get("continue-on-error", False):
                continue
            for line in step.get("run", "").replace("\\\n", "").splitlines():
                if line.lstrip().startswith(executable):
                    args = shlex.split(line, comments=True)
                    if args and args[0] == executable:
                        yield args

    def serial_tests(self, step_id=None):
        for command in self.required_commands(
            "runtime-build", "pnpm", step_id=step_id, directory="${{ runner.temp }}/openclaw-reference"
        ):
            if command[:2] == ["pnpm", "test:serial"]:
                yield command[2:]

    def test_focused_runtime_regressions_are_actual_arguments_in_the_existing_job(self):
        commands = list(self.serial_tests("focused-reliability"))
        self.assertEqual(len(commands), 1)
        targets = commands[0]
        for target in [
            "extensions/telegram/src/bot-message-dispatch.progress-lifecycle.telegram-http.test.ts",
            "src/agents/embedded-agent-runner/run/attempt-finalize.media.test.ts",
            "src/agents/embedded-agent-runner/run/terminal-resolution.test.ts",
            "src/agents/mcp-oauth-refresh.test.ts",
            "src/agents/sessions/compaction/checkpoint.test.ts",
            "src/agents/subagents/registry/subagent-delivery-state.test.ts",
            "src/agents/subagents/registry/subagent-registry-read-snapshot.test.ts",
            "src/agents/tools/message-tool-execution.test.ts",
            "src/audit/execution-owner-binding.test.ts",
            "src/auto-reply/reply/waiting-status.delivery.test.ts",
            "src/config/sessions/session-accessor.sqlite-artifact-planning.test.ts",
            "src/gateway/agent-turn/agent-run-dispatch.owner.test.ts",
            "src/gateway/session-utils.subagent.test.ts",
            "src/infra/diagnostic-tool-execution-liveness.test.ts",
            "src/logging/diagnostic-run-activity-owners.test.ts",
            "src/logging/diagnostic-session-attention.test.ts",
            "src/logging/diagnostic-stuck-session-exec-deadline.test.ts",
        ]:
            self.assertIn(target, targets)
        self.assertEqual(targets[-4:], ["2>&1", "|", "tee", "$RUNNER_TEMP/reference-evidence/focused-reliability.log"])

    def test_qualification_jobs_share_the_default_package(self):
        for name in ("reference-checks", "runtime-checks", "runtime-build"):
            with self.subTest(job=name):
                self.assertIn(
                    ["python3", "scripts/runtime_ci_config.py", ">>", "$GITHUB_OUTPUT"],
                    list(self.required_commands(name, "python3", step_id="runtime")),
                )
                reconstruct = [
                    args for args in self.required_commands(name, "python3")
                    if args[1:2] == ["scripts/reconstruct_runtime.py"]
                    or args[1:3] == ["-B", "scripts/reconstruct_runtime.py"]
                ]
                self.assertEqual(len(reconstruct), 1)
                self.assertIn("--apply", reconstruct[0])
                self.assertFalse(any(arg.split("=", 1)[0] == "--package-dir" for arg in reconstruct[0]))

    def test_every_patched_offline_suite_is_a_native_argument(self):
        root = SCRIPT.parents[1]
        workflow = (root / ".github/workflows/verify-reference.yml").read_text()
        patched = {
            path
            for patch in (root / "runtime/patches").glob("*.patch")
            for path in re.findall(r"^\+\+\+ b/(\S+\.test\.[cm]?[jt]sx?)$", patch.read_text(), re.M)
            if ".live.test." not in path
        }
        self.assertTrue(patched)
        arguments = {arg for command in self.serial_tests() for arg in command}
        self.assertFalse({path for path in MODULE.runtime_targets(workflow) if ".live.test." in path})
        self.assertEqual(set(), patched - arguments)

    def test_a_stale_target_or_checkout_escape_is_a_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            (root / "src").mkdir()
            (root / "src/current.test.ts").write_text("current assertion")
            self.assertEqual(
                ["src/missing.test.ts", "src/../../outside.ts"],
                sorted(MODULE.missing_targets(root, {
                    "src/current.test.ts", "src/missing.test.ts", "src/../../outside.ts",
                }), reverse=True),
            )

    def test_an_existing_symlink_to_an_outside_assertion_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory).resolve()
            checkout = parent / "checkout"
            (checkout / "src").mkdir(parents=True)
            outside = parent / "outside.test.ts"
            outside.write_text("an assertion outside the reconstructed source")
            (checkout / "src/borrowed.test.ts").symlink_to(outside)
            self.assertEqual(
                ["src/borrowed.test.ts"],
                MODULE.missing_targets(checkout, {"src/borrowed.test.ts"}),
            )


if __name__ == "__main__":
    unittest.main()
