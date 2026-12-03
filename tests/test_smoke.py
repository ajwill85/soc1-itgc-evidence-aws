"""Smoke tests for the Milestone 0 scaffold. No cloud calls."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path

import yaml
from faker import Faker
from jsonschema import Draft202012Validator

import itgc
from itgc import __version__
from itgc.cli import find_repo_root, main, validate_controls

PLACEHOLDER_ACCOUNT_ID = re.compile(r"^11111111111[0-9]$")


def test_package_imports() -> None:
    assert __version__
    assert "Coaming, Inc. is not a real company" in itgc.FICTIONAL_BANNER
    assert "Not a SOC report" in itgc.FICTIONAL_BANNER


def test_cli_version_command(capsys) -> None:
    assert main(["version"]) == 0
    assert capsys.readouterr().out.strip() == __version__


def test_console_script_version() -> None:
    script = Path(sys.executable).with_name("itgc")
    completed = subprocess.run(
        [script, "version"],
        check=False,
        capture_output=True,
        text=True,
    )
    assert completed.returncode == 0
    assert completed.stdout.strip() == __version__


def test_version_matches_project_metadata() -> None:
    project = tomllib.loads((find_repo_root() / "pyproject.toml").read_text(encoding="utf-8"))
    assert project["project"]["version"] == __version__
    assert project["project"]["scripts"]["itgc"] == "itgc.cli:main"


def test_controls_match_schema() -> None:
    assert validate_controls() == []


def test_cli_validate_command(capsys) -> None:
    assert main(["validate"]) == 0
    assert "control-objective.schema.json" in capsys.readouterr().out


def test_co02_covers_change_management() -> None:
    document = _load_control("CO-02-change-management.yaml")
    assert document["id"] == "CO-02"
    assert document["status"] == "draft"

    descriptions = " ".join(
        procedure["description"].lower() for procedure in document["test_procedures"]
    )
    assert "approval before deploy" in descriptions
    assert "author" in descriptions and "approver" in descriptions
    assert "emergency" in descriptions

    reports = {item["id"]: item["report"].lower() for item in document["ipe"]}
    assert "pipeline" in reports["IPE-02-01"]
    referenced = {
        ipe_id for procedure in document["test_procedures"] for ipe_id in procedure["ipe_ids"]
    }
    assert "IPE-02-01" in referenced
    assert referenced <= set(reports)

    names = " ".join(source["name"].lower() for source in document["aws_evidence_sources"])
    for needle in ("codepipeline", "codebuild", "ecr", "github", "cloudtrail"):
        assert needle in names
    github = next(
        source for source in document["aws_evidence_sources"] if "github" in source["name"].lower()
    )
    assert github["fictional"] is True


def test_schema_rejects_an_incomplete_control() -> None:
    repo = find_repo_root()
    schema = json.loads(
        (repo / "controls" / "schema" / "control-objective.schema.json").read_text(encoding="utf-8")
    )
    validator = Draft202012Validator(schema)
    document = _load_control("CO-02-change-management.yaml")
    del document["objective"]
    document["control_activities"][0]["nature"] = "corrective"
    assert list(validator.iter_errors(document))


def test_fixtures_run_is_planned(capsys) -> None:
    assert main(["run"]) == 0
    assert "only fixtures mode is planned" in capsys.readouterr().out.lower()


def test_live_mode_is_not_implemented(capsys) -> None:
    code = main(["run", "--mode", "live"])
    captured = capsys.readouterr()
    assert code != 0
    text = f"{captured.err}\n{captured.out}".lower()
    assert "not implemented" in text
    assert "fixtures" in text


def test_account_ids_are_placeholders() -> None:
    document = yaml.safe_load(
        (find_repo_root() / "company" / "aws-accounts.yaml").read_text(encoding="utf-8")
    )
    assert "FICTIONAL" in document["banner"]
    organization = document["organization"]
    names = {organization["management_account"]["name"]}
    account_ids = [str(organization["management_account"]["id"])]
    regions: dict[str, str] = {}
    for unit in organization["organizational_units"]:
        for account in unit["accounts"]:
            names.add(account["name"])
            account_ids.append(str(account["id"]))
            if "region" in account:
                regions[account["name"]] = account["region"]
    assert names == {
        "coaming-dr",
        "coaming-mgmt",
        "coaming-prod",
        "grc-evidence",
        "log-archive",
        "security-audit",
        "shared-cicd",
    }
    assert regions["coaming-prod"] == "us-east-1"
    assert regions["coaming-dr"] == "us-west-2"
    assert all(PLACEHOLDER_ACCOUNT_ID.fullmatch(account_id) for account_id in account_ids)
    assert document["readonly_role_arn_pattern"] == "arn:aws:iam::111111111111:role/PLACEHOLDER"
    assert document["resource_tag"] == "Project=soc1-itgc-evidence-aws"


def test_faker_records_carry_the_fictional_banner() -> None:
    faker = Faker()
    faker.seed_instance(0)
    record = {
        "banner": itgc.FICTIONAL_BANNER,
        "company": "Coaming, Inc.",
        "change_id": faker.bothify("CHG-####"),
    }
    assert record["company"] == "Coaming, Inc."
    assert "Coaming, Inc. is not a real company" in record["banner"]
    assert record["change_id"].startswith("CHG-")
    assert record["change_id"] != "CHG-####"


def test_runtime_dependencies_do_not_include_an_aws_sdk() -> None:
    project = tomllib.loads((find_repo_root() / "pyproject.toml").read_text(encoding="utf-8"))
    dependencies = " ".join(project["project"]["dependencies"]).lower()
    assert "aws" not in dependencies


def _load_control(name: str) -> dict[str, object]:
    loaded = yaml.safe_load((find_repo_root() / "controls" / name).read_text(encoding="utf-8"))
    assert isinstance(loaded, dict)
    return loaded
