# Contributing

Find the [owner of the behavior](docs/18-architecture-evolution.md). Include a focused regression case, the change, and any affected callers, examples and documentation. Keep tests isolated from live accounts and services. For security reports, follow [the security policy](SECURITY.md).

## Repository checks

Use Python 3.12 or later, Git and Node.js. From the repository root, use one disposable Python environment for the repository and workspace tests. The workflow checks use the YAML parser already pinned in the workspace dependencies.

```sh
python3 -m venv /path/to/openclaw-reference-test-env
/path/to/openclaw-reference-test-env/bin/python -m pip install \
  -r workspace/dependencies/requirements.txt pytest jsonschema
python3 -B scripts/validate_repo.py
/path/to/openclaw-reference-test-env/bin/python -B -m unittest discover -s tests -p 'test_*.py'
node --test tests/native-reference-checks.test.mjs workspace/tests/openclaw_runtime_stable_approvals.test.mjs
git diff --check
git diff --cached --check
```

For documentation changes, follow the [quick start](README.md#try-it-locally) in a clean checkout. Run the [workspace installation](docs/17-adoption-guide.md#2-install-a-separate-workspace) in a disposable directory and open its `REFERENCE.md`. Verify links and anchors there as well as in the source tree. The installer rebases paths for the workspace layout.

Keep the README focused on what the project does, how to try it and where to find the code. Update the guide that owns each behavior in place. Use commit history for the sequence of changes. Maintain one title per chapter. Keep an embedded Mermaid diagram and its `diagrams/*.mmd` source identical and review both light and dark renders.

## Workspace behavioral fixtures

The host fixtures exercise macOS filesystem metadata and extended attributes. Use the [environment above](#repository-checks) from the repository root.

```bash
/path/to/openclaw-reference-test-env/bin/python workspace/tests/run_periphery_tests.py
```

Node.js is also required for launcher fixture children. The runner replaces
inherited operator/state bindings with a disposable contract and denies live
provider/service executables. Tests exercise classification, controlled fixture
deletion, archives, process receipts, account-health diagnostics and related
helper contracts. They do not need operator credentials or permission to clean
the host, install launchd services or access real accounts. Keep this runner's
confinement when adding tests; do not run host maintenance as a test substitute.

## Publish a runtime package

The [runtime manifest](runtime/manifest.json) selects one release for installation, reconstruction and CI. Identify the intended upstream, source, distribution and companion commits independently before replacing that package.

1. Validate the reviewed inputs with `scripts/validate_repo.py` and its `--expected-source-commit`, `--expected-distribution-commit` and `--expected-companion-commit` options. Reconstruct the variants from independent clean clones using the [build guide](runtime/README.md). Compare each result with its recorded tree.
2. Check the native archive, dependency notices and tool versions. Map moved or deleted tests to their current behavior owners. Run `python3 -B scripts/validate_runtime_targets.py /path/to/reconstructed-checkout` before submitting.
3. Update the [source map](docs/20-runtime-source-changes.md), guides and [historical references](docs/history/README.md) together. Link to the previous revision for older packages.
4. Inspect the outgoing commits, then verify the remote branch, merge result and downloadable assets. Record any live deployment separately.

## Continuous integration

[Verify reference](https://github.com/josephbergvinson-projects/openclaw-control-plane/actions/workflows/verify-reference.yml) runs on pull requests, pushes to `main` and manual dispatch. The macOS job checks the repository, workspace and companion source. Two Linux jobs run native checks and build the same release. All three must pass for `reconstruct-and-build` to succeed.

Pushes and pull requests use standard GitHub-hosted runners on macOS 15 (Apple Silicon) and Ubuntu 24.04 (x64). For manual qualification, supply the reviewed commits. Selecting `verify_apple` moves the macOS job to a paid Blacksmith macOS 26 runner for additional Apple Silicon checks. Review runner labels and GitHub App access before enabling CI on a fork.

## Publication review

Use synthetic names, resources and data. Inspect each outgoing file, generated artifact, commit author and message. Keep provider tokens, private paths, account data and raw traces out of the public repository.

```sh
python3 -B scripts/validate_repo.py \
  --publication-input /path/to/outgoing-file-or-directory \
  --publication-git-range origin/main..HEAD
```

Use `--publication-patterns /private/path/patterns.json` for additional local checks. This file maps names to regular expressions and stays outside the public checkout. Inspect findings at their source. Keep synthetic exceptions bound to exact content and location.

The scanner covers known credential formats, binary and encoded content, source maps and supported archives within its limits. Review media and unsupported inputs separately. Inspect the actual workflow logs and uploaded artifacts after the run. A clean source diff cannot cover an output that has yet to be generated.
