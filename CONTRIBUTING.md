# Contributing

Find the [owner of the behavior](docs/18-architecture-evolution.md). Include a focused regression case, the change, and any affected callers, examples and documentation. Keep tests isolated from live accounts and services. For security reports, follow [the security policy](SECURITY.md).

## Repository checks

Use Python 3.12 or later, Git and Node.js. From the repository root, run the checks below. Install the test dependencies in [a disposable environment](#workspace-behavioral-fixtures) for the full suite.

```sh
python3 -B scripts/validate_repo.py
python3 -B -m unittest discover -s tests -p 'test_*.py'
node --test tests/native-reference-checks.test.mjs workspace/tests/openclaw_runtime_stable_approvals.test.mjs
git diff --check
git diff --cached --check
```

For documentation changes, follow the [quick start](README.md#try-it-locally) in a clean checkout. Run the [workspace installation](docs/17-adoption-guide.md#2-install-a-separate-workspace) in a disposable directory and open its `REFERENCE.md`. Verify links and anchors there as well as in the source tree. The installer rebases paths for the workspace layout.

Keep the README focused on what the project does, how to try it and where to find the code. Update the guide that owns each behavior in place. Use commit history for the sequence of changes. Maintain one title per chapter. Keep an embedded Mermaid diagram and its `diagrams/*.mmd` source identical and review both light and dark renders.

## Workspace behavioral fixtures

The host fixtures exercise macOS filesystem metadata and extended attributes. Use a separate environment from the repository root.

```bash
python3 -m venv /path/to/openclaw-reference-test-env
/path/to/openclaw-reference-test-env/bin/python -m pip install \
  -r workspace/dependencies/requirements.txt pytest jsonschema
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

Select the intended source, distribution and companion commits independently of the proposed public files. Compare them with the versioned manifest. Reconstruct both variants from independent clean clones using [the build guide](runtime/README.md).

1. Check `upstream`, `source.referenceCommit`, `nativeDistribution.referenceCommit` and `nativeCompanion.sourceCommit` against the reviewed inputs. Compare each reconstructed tree with the matching normalized tree.
2. Verify the native archive, dependency notices and tool versions. Keep private runner configuration and operational evidence out of the published tree.
3. Update the package overview, runtime guide, source map and onboarding instructions together. Keep older reproducible packages discoverable in the [package index](docs/history/README.md).
4. Review the outgoing commits and verify the remote branch, merge result and downloadable assets. Report deployment separately from publication.

The `--expected-source-commit`, `--expected-distribution-commit` and `--expected-companion-commit` options of `validate_repo.py` inspect the compatibility manifest at `runtime/manifest.json`. Use them when changing that manifest. They do not select a package under `runtime/releases/`.

## Continuous integration

[Verify reference](https://github.com/josephbergvinson-projects/openclaw-control-plane/actions/workflows/verify-reference.yml) runs on pull requests, qualifying pushes and manual dispatch. A macOS job checks repository and workspace behavior. Two Linux jobs run native checks and a build on the compatibility source. The `reconstruct-and-build` result combines the jobs. Review the workflow's runner labels and GitHub App access before enabling it on a fork.

Historical package workflows have separate triggers. A package-specific change can select individual editions. Shared reconstruction inputs, missing diff history or manual rebuilds can select a full matrix. Batch related changes and check the path filters before pushing.

## Publication review

Use synthetic names, resources and data. Inspect each outgoing file, generated artifact, commit author and message. Keep provider tokens, private paths, account data and raw traces out of the public repository.

```sh
python3 -B scripts/validate_repo.py \
  --publication-input /path/to/outgoing-file-or-directory \
  --publication-git-range origin/main..HEAD
```

Use `--publication-patterns /private/path/patterns.json` for additional local checks. This file maps names to regular expressions and stays outside the public checkout. Inspect findings at their source. Keep synthetic exceptions bound to exact content and location.

The scanner covers known credential formats, binary and encoded content, source maps and supported archives within its limits. Review media and unsupported inputs separately. Inspect the actual workflow logs and uploaded artifacts after the run. A clean source diff cannot cover an output that has yet to be generated.
