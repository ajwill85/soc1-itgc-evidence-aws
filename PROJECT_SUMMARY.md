# Project summary

## What it is

`soc1-itgc-evidence-aws` is a portfolio scaffold for an audit-side, detective SOC 1 Type 2 ITGC evidence pipeline on AWS. The company is fictional: Coaming, Inc., a spend-management fintech that does not exist. The tree holds the control contract, one change-management objective, a fixtures-mode command line, Rego policies over synthetic evidence fixtures, and the design docs. It does not collect evidence and it does not call AWS.

Portfolio project by AJ Williams ([ajwill.ai](https://ajwill.ai)).

## Inventory

- `controls/schema/control-objective.schema.json` — JSON Schema 2020-12 for a control objective, including activities, evidence sources, IPE, test procedures, frequency-based sampling, CSOC notes, and status.
- `controls/CO-02-change-management.yaml` — change management, design only. Procedures cover approval before deploy, segregation of duties (author is not the approver), and emergency-change review. IPE ids point at pipeline execution, fictional pull-request, and CloudTrail exports. No export is in the repo.
- `company/aws-accounts.yaml` — fictional organization. Account ids are placeholders (`111111111111` and the same pattern). Read-only role ARN pattern: `arn:aws:iam::111111111111:role/PLACEHOLDER`.
- `src/itgc/` — package `itgc`. Console script `itgc` with `validate`, `version`, `run`, and `policy`. `itgc policy` shells out to `opa eval` on `fixtures/` only.
- `policies/itgc/` — Rego v1 `deny` rules and tests for change management (author is not the approver, deploy is strictly after approval, emergency changes need a post-implementation review by someone else), IPE (completeness, accuracy, query id, row count), the manifest (sha256 of 64 hex characters, signature block), and sampling.
- `policies/data/sampling.json` — illustrative frequency floors: annual 1, quarterly 2, monthly 2, weekly 5, daily 25, multiple times per day 25. Commonly cited ranges are monthly 2-5, daily 20-25, and multiple times per day 25-60. This is not a professional standard. CO-02's own rule is unchanged, including daily 15.
- `fixtures/` — synthetic JSON with the fictional-company banner. `allow/` must produce no denies. `deny/` must produce at least one. Role strings are roles, not people. The manifest digest is the sha256 of the labeled synthetic preimage.
- `scripts/install-opa.sh` — OPA v1.23.0 linux/amd64 static binary from the GitHub release. SHA-256 checked before install. Verified 2026-12-03.
- `scripts/check_policy_coverage.py` — fails `make policy` when non-test Rego coverage is under 90%.
- `tests/test_smoke.py` — import, version, schema validation, live-mode refusal, placeholder account ids.
- `tests/test_policies.py` — fixture banner, sample table versus CO-02, OPA pin, coverage gate, `itgc policy`.
- `docs/architecture.md` — target design. Collectors in `grc-evidence` assume read-only roles, write to S3 Object Lock, query IPE with Athena, and record a SHA-256 manifest signed by a KMS ECC P-256 key (ECDSA SHA-256).
- `docs/adr/0001-fixtures-vs-live.md` — fixtures default; CI fixtures-only; live opt-in later from an owner machine; any future live CI job is `workflow_dispatch` with OIDC, a read-only role, a protected environment, and `id-token: write` on that job only.
- `docs/adr/0002-aws-cdk-python.md` — CDK Python, synthesizing to CloudFormation, accepted and not implemented.
- `docs/adr/0003-opa-rego-policies.md` — Rego checks synthetic evidence beside the Python tests. The Rego is detective and works on the evidence side. A later, smaller check of the evidence vault (encryption, Object Lock, versioning, least-privilege access) is planned with the CDK app and is not in this tree.
- `docs/cost-and-teardown.md` — lab price notes that must be re-verified before any live run, and a teardown checklist. `make teardown-check` is Planned and does not exist.
- `.github/workflows/itgc-pipeline.yml` — install the pinned OPA binary, then lint, validate, test, and policy on push to `main` and on pull requests. The job name stays `fixtures`. `contents: read`. No secrets.
- `.github/dependabot.yml` — weekly pip and GitHub Actions updates with a 7-day cooldown.
- `.pre-commit-config.yaml` — gitleaks and ruff, pinned revisions.
- Faker is a dev extra. Population rows, when a later milestone creates them, come from Faker and carry the fictional-company banner. This milestone has no population extract. Control text is hand-written design content for the fictional company.

Resource tag convention, for a future lab only: `Project=soc1-itgc-evidence-aws`.

## Limits

- No CDK app, no collectors, no Athena SQL, no manifest signer, no workpapers, no OSCAL file, no live mode. Rego covers synthetic fixtures only. It does not check a CloudFormation template.
- No AWS API calls and no cloud resources. The Python package does not depend on an AWS SDK. `itgc policy` reads local JSON and the OPA binary.
- The sampling policy does not draw a sample. A deny is a fixture below an illustrative floor, not an exception rate. CO-02 daily remains 15. The Rego floor for daily is 25. Both are design numbers. Neither was applied to a population.
- No real account ids, no real ARNs, no secrets, and no AWS Artifact reports.
- Not a SOC report and not a CPA attestation. Not affiliated with or endorsed by AWS.
- No operating-effectiveness results and no exception rates. A fixture `sample_size` is an input to the policy, not a sample drawn from a population.
- CI cannot deploy or read a lab. See [ADR 0001](docs/adr/0001-fixtures-vs-live.md).
