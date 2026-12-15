from __future__ import annotations

import importlib.util
from pathlib import Path
import re
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/validate_runtime_targets.py"
SPEC = importlib.util.spec_from_file_location("runtime_workflow_targets", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class RuntimeWorkflowTargetsTests(unittest.TestCase):
    def test_only_initial_pull_request_runs_share_a_cancellation_group(self):
        workflow = (SCRIPT.parents[1] / ".github/workflows/verify-reference.yml").read_text()
        group = re.search(r"^concurrency:\n((?:  .+\n)+)", workflow, re.M)
        self.assertIsNotNone(group, "missing workflow concurrency settings")
        self.assertEqual(group[1].splitlines(), [
            "  group: ${{ github.workflow }}-${{ github.run_attempt == 1 && "
            "github.event.pull_request.number || format('run-{0}', github.run_id) }}",
            "  cancel-in-progress: ${{ github.event_name == 'pull_request' && github.run_attempt == 1 }}",
        ])

    def test_blacksmith_runners_preserve_platforms_and_size_jobs_individually(self):
        workflow = (SCRIPT.parents[1] / ".github/workflows/verify-reference.yml").read_text()
        jobs = dict(re.findall(r"^  ([\w-]+):\n(.*?)(?=^  [\w-]+:|\Z)",
                               workflow.split("\njobs:\n", 1)[1], re.M | re.S))
        expected = {
            "reference-checks": ("${{ github.event_name == 'workflow_dispatch' && inputs.verify_apple "
                                 "&& 'blacksmith-6vcpu-macos-26' || 'blacksmith-6vcpu-macos-15' }}"),
            "runtime-checks": "blacksmith-4vcpu-ubuntu-2404",
            "runtime-build": "blacksmith-4vcpu-ubuntu-2404",
            "reconstruct-and-build": "blacksmith-2vcpu-ubuntu-2404",
        }
        self.assertEqual(set(expected), set(jobs))
        for job, runner in expected.items():
            with self.subTest(job=job):
                self.assertEqual([runner], re.findall(r"^    runs-on: (.+)$", jobs[job], re.M))

    def test_runner_migration_keeps_read_only_checkout_and_browser_sandbox(self):
        workflow = (SCRIPT.parents[1] / ".github/workflows/verify-reference.yml").read_text()
        self.assertIn("\npermissions:\n  contents: read\n", workflow)
        self.assertEqual(3, workflow.count("persist-credentials: false"))
        self.assertIn("chromiumSandbox: true", workflow)
        self.assertIn('test "$(sysctl -n kernel.apparmor_restrict_unprivileged_userns)" = "$userns_restriction_before"', workflow)
        self.assertIn('test ! -e "$browser_profile"', workflow)
        self.assertNotIn("--no-sandbox", workflow)
        self.assertNotIn("continue-on-error:", workflow)

    def test_aggregate_gate_requires_all_three_qualification_jobs(self):
        workflow = (SCRIPT.parents[1] / ".github/workflows/verify-reference.yml").read_text()
        gate = workflow.split("\n  reconstruct-and-build:\n", 1)[1]
        self.assertIn("needs: [reference-checks, runtime-checks, runtime-build]", gate)
        self.assertIn("if: always()", gate)
        for variable, job in [("REFERENCE_RESULT", "reference-checks"),
                              ("NATIVE_RESULT", "runtime-checks"),
                              ("BUILD_RESULT", "runtime-build")]:
            self.assertIn(variable + ": ${{ needs." + job + ".result }}", gate)
            self.assertIn(f'test "${variable}" = success', gate)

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

    def test_focused_runtime_regressions_are_actual_arguments_in_the_existing_job(self):
        workflow = (SCRIPT.parents[1] / ".github/workflows/verify-reference.yml").read_text()
        steps = re.split(r"(?=^      - name: )", workflow, flags=re.M)
        focused = next(step for step in steps
                       if re.search(r"^        id: focused-reliability$", step, re.M))
        self.assertIn("working-directory: ${{ runner.temp }}/openclaw-reference", focused)
        self.assertIn("pnpm test:serial", focused)
        targets = MODULE.runtime_targets(focused)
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
            self.assertRegex(focused, r"(?m)^            " + re.escape(target) + r" \\$")
        self.assertIn('2>&1 | tee "$RUNNER_TEMP/reference-evidence/focused-reliability.log"', focused)

    def test_qualification_jobs_share_the_default_package(self):
        root = SCRIPT.parents[1]
        workflow = (root / ".github/workflows/verify-reference.yml").read_text()
        self.assertEqual([root / "runtime/manifest.json"], list((root / "runtime").rglob("manifest.json")))
        jobs = dict(re.findall(r"^  ([\w-]+):\n(.*?)(?=^  [\w-]+:|\Z)",
                               workflow.split("\njobs:\n", 1)[1], re.M | re.S))
        for name in ("reference-checks", "runtime-checks", "runtime-build"):
            with self.subTest(job=name):
                self.assertIn('scripts/runtime_ci_config.py >> "$GITHUB_OUTPUT"', jobs[name])
                self.assertIn("scripts/reconstruct_runtime.py", jobs[name])
                self.assertNotIn("--package-dir", jobs[name])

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
        build = workflow.split("\n  runtime-build:\n", 1)[1].split("\n  reconstruct-and-build:", 1)[0]
        arguments = set(re.findall(r"^ +([\w./+-]+\.test\.[cm]?[jt]sx?)(?: \\)?$", build, re.M))
        self.assertFalse({path for path in MODULE.runtime_targets(workflow) if ".live.test." in path})
        self.assertEqual(set(), patched - (arguments & MODULE.runtime_targets(build)))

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
