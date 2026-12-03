# 0002. AWS CDK with Python for the evidence plane

- Status: Accepted
- Date: 2026-12-03

## Context

The target evidence plane is small and read-only from the workload accounts' point of view: collectors in `grc-evidence`, an S3 bucket with Object Lock, Glue and Athena for IPE queries, and one KMS asymmetric signing key. The application code around that plane is Python. A second language for infrastructure would split the repo for little gain.

Nothing in Milestone 0 is deployed. Account ids are placeholders. The package does not call AWS.

## Decision

Use AWS CDK with Python for the evidence plane, when that plane is implemented. CDK synthesizes to CloudFormation. The app stays small: the read-only collection path and the evidence bucket, not the production workload (EKS, Aurora, and multi-Region DR stay fixtures).

Implementation is later. This milestone does not add a CDK app, a `cdk.json`, or synthesized templates.

## Consequences

- One language covers tests and, later, infrastructure.
- CloudFormation remains the deployment artifact an auditor can read after `cdk synth`.
- `cdk.out/` and `cdk.context.json` are gitignored so synthesis output and context lookups are not committed.
- Until the app exists, teardown is a written checklist ([cost and teardown](../cost-and-teardown.md)), and `make teardown-check` is not a target.
