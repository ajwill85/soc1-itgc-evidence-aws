# soc1-itgc-evidence-aws

This repository is the Milestone 0 scaffold for an audit-side, detective SOC 1 Type 2 evidence pipeline for information technology general controls. It is drawn for Coaming, Inc., a fictional spend-management fintech, and the target platform is AWS. Collectors in a separate evidence account would assume read-only roles, write evidence to an S3 bucket with Object Lock, query information produced by the entity with Athena, and record a SHA-256 manifest signed by a KMS asymmetric key. What is in the tree today is the control schema, one change-management objective, a fixtures-mode command-line skeleton, and the design docs. Data is synthetic. This is not a SOC report, and the code does not call AWS.

Portfolio Project by AJ Williams | [ajwill.ai](https://ajwill.ai)

## Architecture

```
+------------------------------------------------------------------------------+
| AWS Organizations (fictional Coaming, Inc.)                                  |
|                                                                              |
| coaming-mgmt: SCPs, IAM Identity Center                                      |
|                                                                              |
| +-- Security OU -----------------------------------------------------------+ |
| | log-archive: org CloudTrail, Config history                              | |
| | security-audit: Security Hub, Access Analyzer                            | |
| +--------------------------------------------------------------------------+ |
|                                                                              |
| +-- Workloads OU ----------------------------------------------------------+ |
| | shared-cicd: CodePipeline, CodeBuild, ECR                                | |
| | coaming-prod us-east-1: EKS, Aurora PostgreSQL, S3,                      | |
| |   Step Functions, Backup, SSM                                            | |
| | coaming-dr us-west-2: Aurora secondary, S3 replica,                      | |
| |   Backup vault copy                                                      | |
| +--------------------------------------------------------------------------+ |
|                                                                              |
| +-- Audit OU --------------------------------------------------------------+ |
| | grc-evidence: collectors (Step Functions, Lambda)                        | |
| | S3 evidence bucket, Object Lock                                          | |
| | Glue and Athena: IPE queries                                             | |
| | KMS asymmetric key: signs manifest                                       | |
| +--------------------------------------------------------------------------+ |
+------------------------------------------------------------------------------+

        read-only roles
        (coaming-mgmt, log-archive, security-audit,
         shared-cicd, coaming-prod, coaming-dr)
                    |
                    v
        grc-evidence: collectors (Step Functions, Lambda)
                    |
                    v
        S3 evidence bucket, Object Lock
                    |
                    v
        Glue and Athena: IPE queries
                    |
                    v
        Python ITGC tests, sampling, workpapers
                    |
                    v
        Deficiency evaluation
                    |
                    v
        Section 4 draft and OSCAL assessment results
                    |
                    v
        manifest.json: SHA-256 of every artifact
                    |
                    v
        KMS asymmetric key: signs manifest
                    |
                    +--> back to S3 evidence bucket, Object Lock
```

The labels match [docs/architecture.md](docs/architecture.md). Nothing in the drawing is deployed.

## Features

- A JSON Schema (draft 2020-12) for an ITGC control objective, and CO-02 change management written to that schema.
- `itgc validate`, `itgc version`, and `itgc policy`.
- `itgc run` reports that only fixtures mode is planned. `itgc run --mode live` exits nonzero. Live mode is not implemented.
- Rego policies for synthetic change, IPE, manifest, and sampling fixtures. `make policy` runs `opa check --strict`, an `opa fmt` diff gate, `opa test`, and a 90% coverage threshold. `itgc policy` evaluates the fixtures with `opa eval`. No AWS calls.
- A fictional AWS organization map with placeholder account ids (`111111111111` and the same pattern).
- Architecture notes, decision records, and a lab cost and teardown checklist.
- A GitHub Actions workflow that runs the fixtures checks with `contents: read` and no cloud credentials.

## Quick Start

Fixtures mode, from a checkout, with Python 3.12 or newer. No AWS account and no credentials.

```bash
make setup
make validate
make test
```

`make setup` creates a virtual environment and installs the package with dev extras. `make validate` checks every `controls/*.yaml` file. `make test` runs pytest. `make policy` needs the OPA binary (`make install-opa` on linux/amd64). After setup, `make lint` and `make all` run the same checks the workflow runs. `make all` includes policy. The clone-to-green path is in [QUICKSTART.md](QUICKSTART.md).

## Project Structure

```
.
├── .env.example                     # Placeholders only (AWS_PROFILE, ITGC_MODE=fixtures)
├── .github/
│   ├── dependabot.yml               # Weekly pip and GitHub Actions updates, 7-day cooldown
│   └── workflows/
│       └── itgc-pipeline.yml        # Fixtures-mode lint, validate, test, and policy
├── .gitignore                       # Python defaults, plus local env, CDK output, evidence output
├── .pre-commit-config.yaml          # gitleaks and ruff, pinned revisions
├── company/
│   └── aws-accounts.yaml            # Fictional org, placeholder account ids
├── controls/
│   ├── CO-02-change-management.yaml # Change management, design only
│   └── schema/
│       └── control-objective.schema.json
├── DISCLAIMER.md                    # Fictional company; not an attestation
├── docs/
│   ├── adr/
│   │   ├── 0001-fixtures-vs-live.md # Fixtures default; live CI constraints
│   │   ├── 0002-aws-cdk-python.md   # CDK Python accepted; not implemented
│   │   └── 0003-opa-rego-policies.md # Rego on fixtures; template checks planned
│   ├── architecture.md              # Mermaid of the target evidence plane
│   └── cost-and-teardown.md         # Lab price notes and teardown checklist
├── fixtures/                        # Synthetic allow and deny JSON for the policies
├── LICENSE                          # MIT
├── Makefile                         # setup, install-opa, lint, validate, test, policy, all
├── policies/
│   ├── data/
│   │   └── sampling.json            # Illustrative frequency floors, not a standard
│   └── itgc/                        # Rego v1 deny rules and tests
├── PROJECT_SUMMARY.md               # What this is, inventory, and limits
├── pyproject.toml                   # Package itgc under src/
├── QUICKSTART.md                    # Clone to a green make test
├── README.md
├── scripts/
│   ├── check_policy_coverage.py     # Fail make policy under 90% non-test coverage
│   └── install-opa.sh               # Pinned OPA binary, SHA-256 checked
├── SECURITY.md                      # Private reporting via Security Advisories
├── src/
│   └── itgc/
│       ├── __init__.py              # Version and fictional-company banner
│       └── cli.py                   # validate, version, run, policy
└── tests/
    ├── test_policies.py             # Fixtures, sample table, OPA pin, itgc policy
    └── test_smoke.py                # Import, version, CO-02 schema, live mode refused
```

## Skills Demonstrated

- Writing an ITGC control objective with activities, owner roles, IPE completeness and accuracy checks, test procedures, a frequency-based sample-size rule, and complementary subservice organization control notes.
- Putting that contract in JSON Schema draft 2020-12 and validating the YAML with jsonschema.
- Designing a read-only cross-account evidence plane (separate audit account, S3 Object Lock, Athena, SHA-256 manifest, KMS ECC P-256 ECDSA SHA-256). The design is documented. It is not deployed.
- Keeping fixtures as the default so CI has no cloud credentials ([ADR 0001](docs/adr/0001-fixtures-vs-live.md)).
- Checking those fixtures in Rego, separate from the Python that will eventually produce them: segregation of duties, approval before deploy, emergency review, IPE completeness and accuracy, a 64-character SHA-256, a signature block, and an illustrative sample-size floor ([ADR 0003](docs/adr/0003-opa-rego-policies.md)).
- Supply-chain hygiene for a small Python repo: GitHub Actions pinned to commit SHAs, `contents: read`, gitleaks, a Dependabot cooldown, a private vulnerability-reporting path, and an OPA binary pinned to a GitHub release with a SHA-256 check.

## Implementation Status

### Completed

- Milestone 0 scaffold: repository layout, documentation, the control schema, CO-02, the command-line skeleton, fixtures-mode smoke tests, and a CI workflow that does not use AWS.
- OPA/Rego policies and synthetic allow/deny fixtures for change management, IPE, the manifest, and sampling. `make policy` is part of the `fixtures` CI job.

### In progress

- None.

### Planned

- A CDK Python app for the read-only evidence plane, synthesizing to CloudFormation ([ADR 0002](docs/adr/0002-aws-cdk-python.md)).
- Rego (conftest or `opa eval`) on that synthesized template: Object Lock on the evidence bucket, read-only collector roles, no `Resource '*'`, and the `Project` tag on every resource ([ADR 0003](docs/adr/0003-opa-rego-policies.md)). Not in this tree.
- Read-only collectors.
- Athena queries for IPE, and sampling that actually draws from a population.
- Workpapers, deficiency evaluation, a Section 4 draft, and OSCAL assessment results.
- Building `manifest.json` and signing it with the KMS key.
- Live mode, opt-in from an owner machine ([ADR 0001](docs/adr/0001-fixtures-vs-live.md)).
- `make teardown-check` (listed as Planned in [docs/cost-and-teardown.md](docs/cost-and-teardown.md)). It is not a Make target.

## Testing

`make test` runs pytest. The smoke tests import the package, run `itgc version`, validate CO-02 against the schema, and check that live mode exits nonzero. `tests/test_policies.py` checks the synthetic fixtures, the illustrative sample table, the OPA pin, and `itgc policy`. `make validate` checks every `controls/*.yaml` file. `make lint` runs `ruff check` and `ruff format --check`. `make policy` runs `opa check --strict`, `opa fmt --diff --fail`, `opa test -v`, and `opa test --coverage`. Non-test Rego must be at least 90% covered. On OPA 1.23.0, `--diff` alone exits 0; `--fail` is the gate. CI runs setup, the pinned OPA install, lint, validate, test, and policy.

These tests do not examine an operating control. A Rego deny on a seeded fixture shows that the rule fires. It is not an exception rate, a population size, or a sample result. None of those have been produced. Faker is installed for later synthetic populations. This milestone does not generate a population file. Any record a test builds in memory carries the fictional-company banner.

## Security Best Practices

- No secrets in git. `.env.example` is placeholders. `.env*` is ignored, with an exception for `.env.example`.
- Gitleaks is pinned in `.pre-commit-config.yaml`.
- The workflow permission is `contents: read`. Checkout sets `persist-credentials: false`. Actions are pinned to full commit SHAs. OPA is the linux/amd64 static binary for v1.23.0 from the GitHub release. `make install-opa` checks its SHA-256 before installing it.
- The package does not call AWS. Account ids in `company/aws-accounts.yaml` are placeholders, and the role ARN pattern is `arn:aws:iam::111111111111:role/PLACEHOLDER`.
- Live collection is not implemented. A future live path uses an SSO profile on an owner machine, or a `workflow_dispatch` job with GitHub OIDC, a read-only role, and a protected environment. `id-token: write` would be set on that job only. No long-lived access keys. See [ADR 0001](docs/adr/0001-fixtures-vs-live.md).
- Report vulnerabilities through GitHub Security Advisories, not public issues. See [SECURITY.md](SECURITY.md).
- The lab plan uses S3 Object Lock in Governance mode and does not use Compliance mode or Backup Vault Lock compliance mode. This repository does not create those resources. See [docs/cost-and-teardown.md](docs/cost-and-teardown.md).

## License

MIT. See [LICENSE](LICENSE).
