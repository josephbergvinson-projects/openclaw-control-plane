"""Select historical rebuild editions without silently dropping qualification."""
from __future__ import annotations

import json
import os
import re
import subprocess
from collections.abc import Iterable, Sequence


def select_editions(editions: Sequence[str], changed_paths: Iterable[str] | None) -> list[str]:
    """Unknown/manual scope and shared harness changes retain the complete matrix."""
    if changed_paths is None:
        return list(editions)
    changed_packets = set()
    for path in changed_paths:
        parts = path.split("/")
        if len(parts) >= 3 and parts[:2] == ["runtime", "releases"]:
            if parts[2] not in editions:
                return list(editions)
            changed_packets.add(parts[2])
        elif not (path in {"README.md", "runtime/README.md", "CONTRIBUTING.md"}
                  or path.startswith("docs/")):
            return list(editions)
    selected = [edition for edition in editions if edition in changed_packets]
    # An empty diff/selection can mean a renamed or deleted input or incomplete
    # history. Don't represent it as successful qualification of zero editions.
    return selected or list(editions)


def changed_paths(base: str, head: str) -> list[str] | None:
    if not all(re.fullmatch(r"[0-9a-f]{40}", sha) and sha != "0" * 40 for sha in (base, head)):
        return None
    diff = subprocess.run(
        ["git", "diff", "--name-only", "--no-renames", "-z", base, head, "--"],
        check=False, capture_output=True,
    )
    if diff.returncode:
        return None
    return [os.fsdecode(path) for path in diff.stdout.split(b"\0") if path]


def main() -> None:
    editions = json.loads(os.environ["EDITIONS"])
    if not isinstance(editions, list) or not editions or not all(
        isinstance(edition, str) and re.fullmatch(r"[A-Za-z0-9]+(?:[.-][A-Za-z0-9]+)*", edition)
        for edition in editions
    ):
        raise ValueError("expected a nonempty edition catalog")
    paths = changed_paths(os.environ.get("BASE_SHA", ""), os.environ.get("HEAD_SHA", ""))
    print("editions=" + json.dumps(select_editions(editions, paths), separators=(",", ":")))


if __name__ == "__main__":
    main()
