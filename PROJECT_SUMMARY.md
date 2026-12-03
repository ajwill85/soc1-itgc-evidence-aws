# Project summary

## What it is

`soc1-itgc-evidence-aws` is a portfolio scaffold for an audit-side, detective SOC 1 Type 2 ITGC evidence pipeline on AWS. The company is fictional: Coaming, Inc., a spend-management fintech that does not exist. The Milestone 0 tree holds the control contract, one change-management objective, a fixtures-mode command line, and the design docs. It does not collect evidence and it does not call AWS.

Portfolio project by AJ Williams ([ajwill.ai](https://ajwill.ai)).

## Inventory

- `controls/schema/control-objective.schema.json` — JSON Schema 2020-12 for a control objective, including activities, evidence sources, IPE, test procedures, frequency-based sampling, CSOC notes, and status.
- `controls/CO-02-change-management.yaml` — change management, design only. Procedures cover approval before deploy, segregation of duties (author is not the approver), and emergency-change review. IPE ids point at pipeline execution, fictional pull-request, and CloudTrail exports. No export is in the repo.
- `company/aws-accounts.yaml` — fictional organization. Account ids are placeholders (`111111111111` and the same pattern). Read-only role ARN pattern: `arn:aws:iam::111111111111:role/PLACEHOLDER`.
- `src/itgc/` — package `itgc`. Console script `itgc` with `validate`, `version`, and `run`.
- `tests/test_smoke.py` — import, version, schema validation, live-mode refusal, placeholder account ids.
- `docs/architecture.md` — target design. Collectors in `grc-evidence` assume read-only roles, write to S3 Object Lock, query IPE with Athena, and record a SHA-256 manifest signed by a KMS ECC P-256 key (ECDSA SHA-256).
- `docs/adr/0001-fixtures-vs-live.md` — fixtures default; CI fixtures-only; live opt-in later from an owner machine; any future live CI job is `workflow_dispatch` with OIDC, a read-only role, a protected environment, and `id-token: write` on that job only.
- `docs/adr/0002-aws-cdk-python.md` — CDK Python, synthesizing to CloudFormation, accepted and not implemented.
- `docs/cost-and-teardown.md` — lab price notes that must be re-verified before any live run, and a teardown checklist. `make teardown-check` is Planned and does not exist.
- `.github/workflows/itgc-pipeline.yml` — lint, validate, and test on push to `main` and on pull requests. `contents: read`. No secrets.
- `.github/dependabot.yml` — weekly pip and GitHub Actions updates with a 7-day cooldown.
- `.pre-commit-config.yaml` — gitleaks and ruff, pinned revisions.
- Faker is a dev extra. Population rows, when a later milestone creates them, come from Faker and carry the fictional-company banner. This milestone has no population extract. Control text is hand-written design content for the fictional company.

Resource tag convention, for a future lab only: `Project=soc1-itgc-evidence-aws`.

## Limits

- Scaffold only. No CDK app, no collectors, no Athena SQL, no manifest signer, no workpapers, no OSCAL file, no live mode.
- No AWS API calls and no cloud resources. The Python package does not depend on an AWS SDK.
- No real account ids, no real ARNs, no secrets, and no AWS Artifact reports.
- Not a SOC report and not a CPA attestation. Not affiliated with or endorsed by AWS.
- No operating-effectiveness results, sample counts, or exception rates. Those numbers do not exist.
- CI cannot deploy or read a lab. See [ADR 0001](docs/adr/0001-fixtures-vs-live.md).
