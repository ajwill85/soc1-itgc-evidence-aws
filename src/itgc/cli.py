"""Command-line skeleton for the ITGC evidence scaffold.

The only planned mode is fixtures. Live mode is not implemented.
This module does not call AWS.
"""

from __future__ import annotations

import argparse
import json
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
    parser.error(f"unknown command {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
