# 0003. OPA Rego policies for evidence fixtures

- Status: Accepted
- Date: 2026-12-03

## Context

Python tests in this repository check the scaffold: the package imports, CO-02 matches the schema, live mode is refused, and account ids are placeholders. They do not judge an evidence record. Later milestones may produce change records, IPE exports, a SHA-256 manifest, and sample sizes. Those records need a check that is independent of the Python that builds them. A test written next to the producer can share the producer's mistakes.

The same repository will later synthesize a CDK app to CloudFormation ([ADR 0002](0002-aws-cdk-python.md)). That template needs its own checks: Object Lock on the evidence bucket, read-only collector roles, no `Resource '*'`, and the `Project` tag on every resource. That work belongs with the CDK app. This milestone does not add the app.

OPA elsewhere on this account uses Rego v1 (`import rego.v1`, `deny contains msg if`), `opa check --strict`, a format gate, and `opa test`.

## Decision

Check synthetic evidence fixtures with OPA 1.23.0 and Rego v1. Policies live in `policies/itgc/`. The sampling floors live in `policies/data/sampling.json`. Fixtures live in `fixtures/`, split into `allow/` and `deny/` for each record type. Every fixture carries the fictional-company banner.

`make policy` runs `opa check --strict`, `opa fmt --diff --fail`, `opa test -v`, and `opa test --coverage`. Coverage of Rego that is not a `*_test.rego` file must be at least 90 percent. `itgc policy` shells out to `opa eval` on those fixtures only. It does not call AWS.

The binary CI installs is the linux/amd64 static asset from the GitHub release `v1.23.0`. `scripts/install-opa.sh` checks the SHA-256 published with that release before it puts the binary on `PATH`. The pin was verified on 2026-12-03 against the release asset digest and against `opa_linux_amd64_static.sha256`.

The sample-size table is illustrative guidance, not a standard. Figures in this shape are commonly cited in IT audit practice: annual 1, quarterly 2, monthly 2-5, weekly 5, daily 20-25, and multiple times per day 25-60. Where that guidance gives a range, the file uses one floor: monthly 2, daily 25, and multiple times per day 25. It is not an AICPA or PCAOB requirement, and it is not a sample-size conclusion for Coaming, Inc. CO-02's design rule is unchanged, including daily 15.

CloudFormation policy is planned. When the CDK app exists, a later change will run conftest, or `opa eval`, on the synthesized template and deny a bucket without Object Lock, a collector role that is not read-only, a statement with `Resource '*'`, and a resource missing the tag `Project=soc1-itgc-evidence-aws`. This decision does not add that policy, a CDK app, or a template.

## Consequences

- A fixture that breaks segregation of duties, approval order, emergency review, IPE fields, the manifest, or the illustrative sample floor fails CI even when the Python tests stay green.
- On OPA 1.23.0, `opa fmt --diff` prints a diff and exits 0. `--fail` is what makes a diff a failure. The Make target passes both flags.
- Coverage below 90 percent fails `make policy`. Test files are not part of that percentage.
- The two daily sample-size numbers are different on purpose. CO-02 says 15. The Rego table says 25. Neither number is a result from a population, because no population has been sampled.
- CI still has no AWS credentials. The new download is the pinned OPA binary.
- Template policy waits for the CDK pull request.
