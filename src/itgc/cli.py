"""Command-line skeleton for the ITGC evidence scaffold.

The only planned mode is fixtures. Live mode is not implemented.
`itgc policy` evaluates local fixture JSON with the OPA binary.
This module does not call AWS.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError, ValidationError

from itgc import __version__

SCHEMA_PATH = Path("controls") / "schema" / "control-objective.schema.json"


def find_repo_root() -> Path:
    """Locate the checkout that holds the control schema."""
    starts = [Path.cwd(), Path(__file__).resolve().parent]
    seen: set[Path] = set()
    for start in starts:
        for candidate in (start, *start.parents):
            if candidate in seen:
                continue
            seen.add(candidate)
            if (candidate / SCHEMA_PATH).is_file():
                return candidate
    raise FileNotFoundError(
        "Could not find controls/schema/control-objective.schema.json. "
        "Run this command from a checkout of soc1-itgc-evidence-aws."
    )


def validate_controls(root: Path | None = None) -> list[str]:
    """Validate every controls/*.yaml file. Return human-readable errors."""
    repo = root or find_repo_root()
    schema_file = repo / SCHEMA_PATH
    schema = json.loads(schema_file.read_text(encoding="utf-8"))
    try:
        Draft202012Validator.check_schema(schema)
    except SchemaError as exc:
        return [f"{SCHEMA_PATH.as_posix()}: invalid schema: {exc.message}"]

    validator = Draft202012Validator(schema)
    control_files = sorted((repo / "controls").glob("*.yaml"))
    if not control_files:
        return ["no control YAML files found under controls/"]

    errors: list[str] = []
    for path in control_files:
        document = yaml.safe_load(path.read_text(encoding="utf-8"))
        relative = path.relative_to(repo).as_posix()
        found = sorted(validator.iter_errors(document), key=lambda item: list(item.path))
        for error in found:
            errors.append(f"{relative}: {_location(error)}: {error.message}")
        if isinstance(document, dict):
            errors.extend(_dangling_ipe_ids(relative, document))
    return errors


def _location(error: ValidationError) -> str:
    json_path = getattr(error, "json_path", None)
    if isinstance(json_path, str) and json_path:
        return json_path
    parts = [str(part) for part in error.path]
    return "/".join(parts) if parts else "<root>"


def _dangling_ipe_ids(relative: str, document: dict[str, object]) -> list[str]:
    ipe = document.get("ipe")
    procedures = document.get("test_procedures")
    if not isinstance(ipe, list) or not isinstance(procedures, list):
        return []
    known = {
        item.get("id") for item in ipe if isinstance(item, dict) and isinstance(item.get("id"), str)
    }
    errors: list[str] = []
    for index, procedure in enumerate(procedures):
        if not isinstance(procedure, dict):
            continue
        refs = procedure.get("ipe_ids")
        if not isinstance(refs, list):
            continue
        for ref in refs:
            if ref not in known:
                errors.append(
                    f"{relative}: test_procedures[{index}].ipe_ids: unknown IPE id {ref!r}"
                )
    return errors


def _cmd_version() -> int:
    print(__version__)
    return 0


def _cmd_validate() -> int:
    try:
        errors = validate_controls()
    except FileNotFoundError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    if errors:
        for line in errors:
            print(line, file=sys.stderr)
        return 1
    print("Validated controls/*.yaml against controls/schema/control-objective.schema.json.")
    return 0


def evaluate_fixtures(root: Path, opa: str = "opa") -> list[str]:
    """Compare fixtures to data.itgc.deny. Return human-readable failures.

    Files under an allow directory must produce no denies. Files under a deny
    directory must produce at least one. This shells out to opa and reads
    local JSON only.
    """
    fixtures = sorted((root / "fixtures").rglob("*.json"))
    if not fixtures:
        return ["no fixture JSON files found under fixtures/"]

    failures: list[str] = []
    for path in fixtures:
        relative = path.relative_to(root).as_posix()
        expectation = _fixture_expectation(path)
        if expectation is None:
            failures.append(f"{relative}: not under allow/ or deny/")
            continue
        count, detail = _deny_count(root, opa, path)
        if count is None:
            failures.append(f"{relative}: opa eval failed: {detail}")
            continue
        if expectation == "allow" and count != 0:
            failures.append(f"{relative}: expected no denies, found {count}: {detail}")
        elif expectation == "deny" and count == 0:
            failures.append(f"{relative}: expected a deny, found none")
    return failures


def _fixture_expectation(path: Path) -> str | None:
    if "allow" in path.parts:
        return "allow"
    if "deny" in path.parts:
        return "deny"
    return None


def _deny_count(root: Path, opa: str, fixture: Path) -> tuple[int | None, str]:
    completed = _opa_eval(root, opa, fixture, "count(data.itgc.deny)")
    if completed.returncode != 0:
        return None, (completed.stderr or completed.stdout).strip()
    raw = completed.stdout.strip()
    try:
        count = int(raw)
    except ValueError:
        return None, f"unexpected opa output {raw!r}"
    if count == 0:
        return 0, ""
    messages = _opa_eval(root, opa, fixture, "data.itgc.deny")
    detail = messages.stdout.strip() if messages.returncode == 0 else raw
    return count, detail


def _opa_eval(root: Path, opa: str, fixture: Path, query: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            opa,
            "eval",
            "--format",
            "raw",
            "--data",
            str(root / "policies"),
            "--input",
            str(fixture),
            query,
        ],
        check=False,
        capture_output=True,
        text=True,
    )


def _cmd_run(mode: str) -> int:
    if mode == "live":
        print(
            "Live mode is not implemented. Only fixtures mode is planned. "
            "This scaffold does not call AWS.",
            file=sys.stderr,
        )
        return 2
    print("Only fixtures mode is planned. Fixture execution is not implemented in this scaffold.")
    return 0


def _cmd_policy() -> int:
    if shutil.which("opa") is None:
        print(
            "opa is not on PATH. Run make install-opa, then retry. "
            "This command only evaluates local fixtures. It does not call AWS.",
            file=sys.stderr,
        )
        return 2
    try:
        failures = evaluate_fixtures(find_repo_root())
    except FileNotFoundError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    if failures:
        for line in failures:
            print(line, file=sys.stderr)
        return 1
    print("Evaluated fixtures against data.itgc.deny. Synthetic data; not an attestation.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="itgc",
        description=(
            "ITGC evidence scaffold for fictional Coaming, Inc. "
            "Synthetic data only. Fixtures mode is planned; live mode is not implemented."
        ),
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser(
        "validate",
        help="Validate controls/*.yaml against the control-objective schema",
    )
    subparsers.add_parser("version", help="Print the package version")
    run_parser = subparsers.add_parser(
        "run",
        help="Run collection (fixtures is planned; live is not implemented)",
    )
    subparsers.add_parser(
        "policy",
        help="Evaluate synthetic fixtures with OPA (no AWS calls)",
    )
    run_parser.add_argument(
        "--mode",
        choices=("fixtures", "live"),
        default="fixtures",
        help="fixtures (default, planned) or live (not implemented)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "version":
        return _cmd_version()
    if args.command == "validate":
        return _cmd_validate()
    if args.command == "run":
        return _cmd_run(args.mode)
    if args.command == "policy":
        return _cmd_policy()
    parser.error(f"unknown command {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
