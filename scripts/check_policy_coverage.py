"""Fail when OPA coverage of non-test Rego is below the given percent."""

from __future__ import annotations

import json
import sys


def coverage_percent(report: dict[str, object]) -> float:
    """Return coverage of Rego files whose names do not end in _test.rego."""
    files = report.get("files")
    if not isinstance(files, dict) or not files:
        raise ValueError("coverage report has no files")

    covered = 0
    total = 0
    for path, info in files.items():
        if not isinstance(path, str) or not path.endswith(".rego"):
            continue
        if path.endswith("_test.rego"):
            continue
        if not isinstance(info, dict):
            raise ValueError(f"coverage entry for {path} is not an object")
        file_covered = int(info.get("covered_lines") or 0)
        file_missing = int(info.get("not_covered_lines") or 0)
        if file_covered + file_missing == 0:
            raise ValueError(f"coverage entry for {path} has no line counts")
        covered += file_covered
        total += file_covered + file_missing

    if total == 0:
        raise ValueError("no non-test Rego lines in the coverage report")
    return 100.0 * covered / total


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: check_policy_coverage.py <minimum-percent>", file=sys.stderr)
        return 2
    minimum = float(args[0])
    report = json.load(sys.stdin)
    if not isinstance(report, dict):
        print("coverage report is not an object", file=sys.stderr)
        return 1
    try:
        percent = coverage_percent(report)
    except (TypeError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(f"policy coverage: {percent:.1f}% (non-test Rego)")
    if percent + 1e-9 < minimum:
        print(
            f"policy coverage {percent:.1f}% is below the {minimum:g}% threshold",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
