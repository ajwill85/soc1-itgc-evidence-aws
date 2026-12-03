# Architecture

Collectors run in a separate `grc-evidence` account and assume read-only roles in the other accounts. Evidence is written to an S3 bucket with Object Lock. Glue and Athena run the IPE queries. `manifest.json` stores the SHA-256 digest of every artifact, and a KMS asymmetric key (ECC P-256) signs that manifest with ECDSA SHA-256. The signature is written back to the evidence bucket.

That is the target design for fictional Coaming, Inc. Synthetic fixture records for change management, IPE, the manifest, and sampling are checked by the Rego policies in `policies/itgc/`. Checks on a synthesized CloudFormation template (Object Lock on the evidence bucket, read-only collector roles, no `Resource '*'`, and the `Project` tag on every resource) are planned with the CDK app. See [ADR 0003](adr/0003-opa-rego-policies.md). This scaffold does not create accounts, roles, buckets, keys, or pipelines. Account ids in [company/aws-accounts.yaml](../company/aws-accounts.yaml) are placeholders. Any future lab resource uses the tag `Project=soc1-itgc-evidence-aws`.

```mermaid
flowchart LR
  subgraph ORG["AWS Organizations (fictional Coaming, Inc.)"]
    MGMT["coaming-mgmt: SCPs, IAM Identity Center"]
    subgraph SEC["Security OU"]
      LOGA["log-archive: org CloudTrail, Config history"]
      SECA["security-audit: Security Hub, Access Analyzer"]
    end
    subgraph WL["Workloads OU"]
      CICD["shared-cicd: CodePipeline, CodeBuild, ECR"]
      PROD["coaming-prod us-east-1: EKS, Aurora PostgreSQL, S3, Step Functions, Backup, SSM"]
      DR["coaming-dr us-west-2: Aurora secondary, S3 replica, Backup vault copy"]
    end
    subgraph AUD["Audit OU"]
      COL["grc-evidence: collectors (Step Functions, Lambda)"]
      VAULT[("S3 evidence bucket, Object Lock")]
      ATH["Glue and Athena: IPE queries"]
      KMS["KMS asymmetric key: signs manifest"]
    end
  end
  MGMT & LOGA & SECA & CICD & PROD & DR -->|read-only roles| COL
  COL --> VAULT
  VAULT --> ATH
  ATH --> TESTS["Python ITGC tests, sampling, workpapers"]
  TESTS --> DEF["Deficiency evaluation"]
  DEF --> REPORT["Section 4 draft and OSCAL assessment results"]
  REPORT --> MAN["manifest.json: SHA-256 of every artifact"]
  MAN --> KMS
  KMS --> VAULT
```
