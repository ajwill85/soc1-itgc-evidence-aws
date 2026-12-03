"""Fixture policy checks. No cloud calls. OPA is invoked only when it is on PATH."""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

import itgc
from itgc.cli import evaluate_fixtures, find_repo_root, main

PLACEHOLDER_ACCOUNT_ID = re.compile(r"^11111111111[0-9]$")
OPA_VERSION = "1.23.0"
OPA_SHA256 = "5a3fe2aee94c370a5cdf59acca2101e2a48ae17d2cf911d45f0af6cdd3fe4e6a"
SAMPLE_FLOORS = {
    "annual": 1,
    "quarterly": 2,
    "monthly": 2,
    "weekly": 5,
    "daily": 25,
    "multiple_times_per_day": 25,
}


def test_fixtures_are_synthetic_and_classified() -> None:
    repo = find_repo_root()
    fixtures = sorted((repo / "fixtures").rglob("*.json"))
    assert fixtures
    for path in fixtures:
        document = json.loads(path.read_text(encoding="utf-8"))
        relative = path.relative_to(repo).as_posix()
        assert document["banner"] == itgc.FICTIONAL_BANNER
        assert document["company"] == "Coaming, Inc."
        assert document["fictional"] is True
        assert document["record_type"] == path.relative_to(repo / "fixtures").parts[0]
        assert ("allow" in path.parts) ^ ("deny" in path.parts), relative
        text = path.read_text(encoding="utf-8")
        assert "AKIA" not in text
        assert "ASIA" not in text
        assert "BEGIN PRIVATE" not in text
        # Account id in an ARN sits between colons. Do not scan the key id:
        # a nil UUID ends in twelve digits and is not an account id.
        for account_id in re.findall(r":(\d{12}):", text):
            assert PLACEHOLDER_ACCOUNT_ID.fullmatch(account_id), relative


def test_signed_manifest_digest_is_the_labeled_preimage() -> None:
    repo = find_repo_root()
    document = json.loads(
        (repo / "fixtures" / "manifest" / "allow" / "signed.json").read_text(encoding="utf-8")
    )
    artifact = document["artifacts"][0]
    digest = hashlib.sha256(artifact["synthetic_preimage"].encode()).hexdigest()
    assert artifact["sha256"] == digest
    assert len(artifact["sha256"]) == 64
    assert document["signature"]["key_id"].startswith("arn:aws:kms:us-east-1:111111111117:key/")


def test_sampling_table_is_illustrative_and_does_not_rewrite_co02() -> None:
    repo = find_repo_root()
    table = json.loads((repo / "policies" / "data" / "sampling.json").read_text(encoding="utf-8"))
    assert table["minimums"] == SAMPLE_FLOORS
    assert "Not a professional standard" in table["notes"]
    policy = (repo / "policies" / "itgc" / "sampling.rego").read_text(encoding="utf-8")
    comment = " ".join(
        line.lstrip("#").strip() for line in policy.splitlines() if line.startswith("#")
    )
    assert "not a professional standard" in comment
    assert "illustrative" in comment.lower()
    control = yaml.safe_load(
        (repo / "controls" / "CO-02-change-management.yaml").read_text(encoding="utf-8")
    )
    rule = control["sampling"]["frequency_based_sample_size"]["rule"]
    assert rule["daily"] == 15
    assert rule["many_times_per_day"] == 25
    assert table["minimums"]["daily"] == 25
    assert table["minimums"]["multiple_times_per_day"] == 25


def test_coverage_gate_ignores_test_files() -> None:
    script = find_repo_root() / "scripts" / "check_policy_coverage.py"
    report = {
        "files": {
            "policies/itgc/example.rego": {
                "covered_lines": 8,
                "not_covered_lines": 2,
                "coverage": 80,
            },
            "policies/itgc/example_test.rego": {"covered_lines": 100, "coverage": 100},
        }
    }
    low = _run_coverage(script, report, "90")
    assert low.returncode == 1
    assert "80.0%" in low.stdout
    assert "below" in low.stderr

    passing = {
        "files": {
            "policies/itgc/example.rego": {
                "covered_lines": 9,
                "not_covered_lines": 1,
                "coverage": 90,
            }
        }
    }
    high = _run_coverage(script, passing, "90")
    assert high.returncode == 0
    assert "policy coverage: 90.0%" in high.stdout


def test_opa_pin_is_the_verified_github_release() -> None:
    script = (find_repo_root() / "scripts" / "install-opa.sh").read_text(encoding="utf-8")
    assert f"OPA_VERSION={OPA_VERSION}" in script
    assert f"OPA_SHA256={OPA_SHA256}" in script
    assert "sha256sum -c -" in script
    assert "github.com/open-policy-agent/opa/releases/download/" in script
    assert script.startswith("#!/usr/bin/env bash\n")


def test_workflow_runs_policy_inside_the_fixtures_job() -> None:
    repo = find_repo_root()
    text = (repo / ".github" / "workflows" / "itgc-pipeline.yml").read_text(encoding="utf-8")
    document = yaml.safe_load(text)
    fixtures = document["jobs"]["fixtures"]
    assert fixtures["name"] == "fixtures"
    assert document["permissions"] == {"contents": "read"}
    assert "persist-credentials: false" in text
    assert "make install-opa" in text
    assert "make policy" in text
    assert "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1" in text
    assert "actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0" in text
    joined = "\n".join(step.get("run", "") for step in fixtures["steps"] if isinstance(step, dict))
    assert "make policy" in joined
    assert "id-token" not in text


def test_policy_command_requires_opa(monkeypatch, capsys) -> None:
    monkeypatch.setattr("itgc.cli.shutil.which", lambda _name: None)
    assert main(["policy"]) == 2
    captured = capsys.readouterr()
    assert "install-opa" in captured.err
    assert "does not call AWS" in captured.err


def test_policy_command_classifies_allow_and_deny(monkeypatch, capsys) -> None:
    monkeypatch.setattr("itgc.cli.shutil.which", lambda _name: "/usr/bin/opa")

    def fake_run(args, **_kwargs):
        fixture = args[args.index("--input") + 1]
        query = args[-1]
        count = 0 if "/allow/" in fixture.replace("\\", "/") else 1
        stdout = f"{count}\n" if query.startswith("count") else '["denied"]\n'
        return subprocess.CompletedProcess(args, 0, stdout=stdout, stderr="")

    monkeypatch.setattr("itgc.cli.subprocess.run", fake_run)
    assert main(["policy"]) == 0
    assert "not an attestation" in capsys.readouterr().out


def test_policy_command_flags_a_clean_fixture_that_denies(monkeypatch, capsys) -> None:
    monkeypatch.setattr("itgc.cli.shutil.which", lambda _name: "/usr/bin/opa")

    def fake_run(args, **_kwargs):
        query = args[-1]
        stdout = "1\n" if query.startswith("count") else '["CO-02 SoD: example"]\n'
        return subprocess.CompletedProcess(args, 0, stdout=stdout, stderr="")

    monkeypatch.setattr("itgc.cli.subprocess.run", fake_run)
    assert main(["policy"]) == 1
    assert "expected no denies" in capsys.readouterr().err


def test_policy_command_evaluates_fixtures_when_opa_is_installed(capsys) -> None:
    if not _opa_on_path():
        pytest.skip("opa is not on PATH")
    assert main(["policy"]) == 0
    assert "data.itgc.deny" in capsys.readouterr().out
    assert evaluate_fixtures(find_repo_root()) == []


def _run_coverage(
    script: Path, report: dict[str, object], minimum: str
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(script), minimum],
        check=False,
        capture_output=True,
        text=True,
        input=json.dumps(report),
    )


def _opa_on_path() -> bool:
    completed = subprocess.run(
        ["opa", "version"],
        check=False,
        capture_output=True,
        text=True,
    )
    return completed.returncode == 0
