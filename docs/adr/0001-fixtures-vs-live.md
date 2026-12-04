# 0001. Fixtures versus live collection

- Status: Accepted
- Date: 2026-12-03

## Context

The evidence pipeline is for fictional Coaming, Inc. and is a portfolio scaffold in `soc1-itgc-evidence-aws`. Continuous integration has to prove that the control schema, tests, and package still work. It must not need a cloud account, a secret, or a long-lived access key to do that.

A later milestone may read AWS APIs. That path is easy to get wrong: a pull request workflow with stored keys, or a `pull_request_target` job, would put credentials next to untrusted code. This repository does not do that.

## Decision

Fixtures mode is the default. `ITGC_MODE=fixtures` is the only mode the scaffold plans to run. The command-line `run` entry point says that fixtures execution is planned. `--mode live` exits nonzero because live mode is not implemented.

CI is fixtures-only. The workflow `itgc-pipeline` runs `make setup`, `make install-opa`, `make lint`, `make validate`, `make test`, and `make policy`. It sets `permissions: contents: read`, checks out with `persist-credentials: false`, and does not receive AWS credentials. The OPA binary is a pinned GitHub release asset with a SHA-256 check. See [ADR 0003](0003-opa-rego-policies.md).

Live mode, if it is built later, is opt-in from the owner's machine through an IAM Identity Center SSO profile (the placeholder name is `coaming-lab-readonly`). It is not the default, and it is not what CI runs.

Any future live CI job is `workflow_dispatch` only. That job uses GitHub OIDC to assume a read-only role, in a protected environment. `id-token: write` is set on that job only. The job never uses long-lived access keys. This repository does not define that job.

## Consequences

- A pull request can go green with no AWS account.
- Live collection cannot sneak into the default workflow.
- The owner has to be present, on a machine with SSO, before any future live command runs.
- A live CI job still has to be designed, reviewed, and protected before it exists. Until then, `itgc run --mode live` fails closed.
