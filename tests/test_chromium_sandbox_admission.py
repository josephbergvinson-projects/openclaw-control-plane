from __future__ import annotations

from pathlib import Path
import subprocess
import tempfile
import unittest

import yaml


ROOT = Path(__file__).resolve().parents[1]


class ChromiumSandboxAdmissionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        workflow = yaml.safe_load((ROOT / ".github/workflows/verify-reference.yml").read_text())
        cls.steps = workflow["jobs"]["runtime-build"]["steps"]
        cls.by_id = {step["id"]: step for step in cls.steps if "id" in step}

    def run_admission(self, directory, *, restriction=None, apparmor=None,
                      mode="", browser="/fixture/chromium/chrome"):
        root = Path(directory)
        module = root / "sys/module"
        module.mkdir(parents=True)
        if apparmor is not None:
            parameters = module / "apparmor/parameters"
            parameters.mkdir(parents=True)
            if apparmor != "unreadable":
                (parameters / "enabled").write_text(apparmor)
        restriction_file = root / "proc/sys/kernel/apparmor_restrict_unprivileged_userns"
        if restriction is not None:
            restriction_file.parent.mkdir(parents=True)
            restriction_file.write_text(restriction)
        profile = root / "etc/apparmor.d/openclaw-reference-chromium"
        profile.parent.mkdir(parents=True)
        if mode == "existing-profile":
            profile.write_text("existing profile")
        admission = self.by_id["admit-chromium"]["run"]
        # Replace only kernel/filesystem boundaries; execute the actual workflow
        # shell with fake sysctl/sudo/stat, never alter the test host's policy.
        admission = admission.replace("/proc/sys/kernel/", "./proc/sys/kernel/")
        admission = admission.replace("/sys/module", "./sys/module")
        admission = admission.replace("/etc/apparmor.d/", "./etc/apparmor.d/")
        prelude = r'''
sysctl() {
  printf 'sysctl %s\n' "$*" >> "$FIXTURE_ROOT/calls"
  if [ "$MODE" = sysctl-failure ]; then return 1; fi
  if [ "$1" = -n ]; then
    cat "$FIXTURE_ROOT/proc/sys/kernel/apparmor_restrict_unprivileged_userns"
  else
    printf 'kernel.apparmor_restrict_unprivileged_userns = fixture\n'
  fi
}
sudo() {
  printf 'sudo %s\n' "$*" >> "$FIXTURE_ROOT/calls"
  if [ "$1" = tee ]; then
    command tee "$2"
  elif [ "$1" = apparmor_parser ]; then
    if [ "$MODE" = parser-failure ]; then return 1; fi
    if [ "$MODE" = changed-restriction ]; then
      printf '0' > "$FIXTURE_ROOT/proc/sys/kernel/apparmor_restrict_unprivileged_userns"
    fi
  else
    return 99
  fi
}
stat() {
  if [ "$MODE" = missing-sysfs ]; then printf 'tmpfs\n'; else printf 'sysfs\n'; fi
}
'''
        script = root / "admission.sh"
        script.write_text(prelude + admission)
        result = subprocess.run(["/bin/bash", "-e", str(script)], cwd=root,
                                env={"PATH": "/usr/bin:/bin", "FIXTURE_ROOT": str(root),
                                     "MODE": mode, "PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH": browser},
                                capture_output=True, text=True)
        calls = (root / "calls").read_text() if (root / "calls").exists() else ""
        return result, calls, profile

    def test_host_capabilities_preserve_restrictions_and_fail_closed(self):
        cases = [
            ("restricted", "1", "Y", "", True, True),
            ("existing-unrestricted-setting", "0", "Y", "", True, True),
            ("kernel-without-apparmor", None, None, "", True, False),
            ("kernel-disabled-apparmor", None, "N", "", True, False),
            ("enabled-with-missing-interface", None, "Y", "", False, False),
            ("unknown-apparmor-state", None, "unknown", "", False, False),
            ("unreadable-apparmor-state", None, "unreadable", "", False, False),
            ("missing-kernel-interfaces", None, None, "missing-sysfs", False, False),
            ("sysctl-read-failure", "1", "Y", "sysctl-failure", False, False),
            ("profile-load-failure", "1", "Y", "parser-failure", False, True),
            ("restriction-changed", "1", "Y", "changed-restriction", False, True),
            ("preexisting-policy", "1", "Y", "existing-profile", False, False),
        ]
        for name, restriction, apparmor, mode, success, loaded in cases:
            with self.subTest(name=name), tempfile.TemporaryDirectory(prefix="browser fixture ") as directory:
                result, calls, profile = self.run_admission(
                    directory, restriction=restriction, apparmor=apparmor, mode=mode)
                self.assertEqual(success, result.returncode == 0, result.stdout + result.stderr)
                self.assertEqual(loaded, "sudo apparmor_parser -r" in calls)
                self.assertNotIn("sysctl -w", calls)
                if restriction is None:
                    self.assertEqual("", calls)
                    self.assertFalse(profile.exists())
                elif success:
                    self.assertIn('profile openclaw-reference-chromium "/fixture/chromium/chrome"',
                                  profile.read_text())
                    self.assertIn("userns,", profile.read_text())
                    self.assertEqual(restriction, (Path(directory) /
                        "proc/sys/kernel/apparmor_restrict_unprivileged_userns").read_text())
                elif mode == "existing-profile":
                    self.assertEqual("existing profile", profile.read_text())

    def test_unsafe_browser_path_fails_before_policy_changes(self):
        with tempfile.TemporaryDirectory() as directory:
            result, calls, profile = self.run_admission(
                directory, restriction="1", apparmor="Y", browser='/fixture/chrome" bad')
            self.assertNotEqual(0, result.returncode)
            self.assertEqual("", calls)
            self.assertFalse(profile.exists())

    def test_sandbox_startup_remains_an_unconditional_gate_before_build(self):
        admission = self.by_id["admit-chromium"]
        startup = self.by_id["managed-chromium"]
        build = self.by_id["build"]
        self.assertLess(self.steps.index(admission), self.steps.index(startup))
        self.assertLess(self.steps.index(startup), self.steps.index(build))
        for step in (admission, startup):
            self.assertNotIn("if", step)
            self.assertFalse(step.get("continue-on-error", False))
        self.assertIn("chromium.launch(", startup["run"])
        self.assertIn("chromiumSandbox: true", startup["run"])
        self.assertNotIn("--no-sandbox", startup["run"])


if __name__ == "__main__":
    unittest.main()
