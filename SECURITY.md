# Security

## Reporting a vulnerability

Report security issues privately through GitHub Security Advisories:

[https://github.com/ajwill85/soc1-itgc-evidence-aws/security/advisories/new](https://github.com/ajwill85/soc1-itgc-evidence-aws/security/advisories/new)

Do not open a public GitHub issue for a suspected vulnerability.

Private vulnerability reporting is a repository setting the owner turns on. Until that setting is enabled, the advisory form may be unavailable. Do not switch the report to a public issue. Use the advisory flow once it is enabled.

## What this repository holds

This is a fixtures-mode scaffold for fictional Coaming, Inc. It does not contain customer data, production credentials, or cloud resources. `.env.example` has placeholders only. Real environment files are gitignored.

Gitleaks is pinned in `.pre-commit-config.yaml` for local commits. The GitHub Actions workflow grants `contents: read` and does not receive cloud credentials. CI installs OPA v1.23.0 from the GitHub release and checks the SHA-256 in `scripts/install-opa.sh` before using it. See [ADR 0001](docs/adr/0001-fixtures-vs-live.md).

See [DISCLAIMER.md](DISCLAIMER.md).
