# Cost and teardown

Nothing in this repository is deployed. The table is a lab plan for a later milestone, not a quote and not a bill. Re-verify every price on the AWS pricing pages, and the allowances on the AWS Free Tier page, before any live run. Figures below are planning notes recorded with this scaffold.

Resource tag for any future lab resource: `Project=soc1-itgc-evidence-aws`. Keep the portfolio website account out of the project.

## Planning prices

| Service | Pricing | Lab plan |
| --- | --- | --- |
| Organizations, IAM Identity Center, IAM | No additional charge | One or two new member accounts; keep the website account out of the project |
| S3 with Object Lock | No extra charge for Object Lock; normal S3 storage/request charges | Governance mode, 1-day default retention, a few MB |
| KMS asymmetric signing key | $1/key/month; asymmetric requests billed, not in 20,000-request free tier | One key; schedule deletion after demo (7-day minimum) |
| Athena and Glue | $5/TB scanned, 10 MB minimum per query | Partitioned Parquet of a few MB; a few hundred queries stay under a few cents |
| AWS Config | $0.003/continuous CI, $0.012/daily CI, $0.001/rule evaluation; no free tier | Lab resource types only, daily recording, demo windows only |
| Security Hub CSPM | 30-day free trial per account/Region, then $0.0010/check for first 100,000 checks/month; needs Config; newer per-resource plan exists | Enable for one capture window inside trial, then disable |
| IAM Access Analyzer | External access free; unused access $0.20/role or user/month | External always; unused-access only during demo |
| CloudTrail | First copy of management events to S3 free; data events and Lake extra | Management events only |
| SSM Patch Manager | No additional charge on EC2 | One small Amazon Linux instance, terminated after demo |
| AWS Backup and restore testing | Pay for backup storage and restores | Tiny DynamoDB table or small EBS volume, daily plan for one week, never Vault Lock compliance mode |
| Step Functions, EventBridge, CloudWatch, Lambda | Small always-free allowances; confirm on Free Tier page | Handful of executions/day |
| EKS, Aurora, multi-Region DR | Not free (hourly + transfer) | Not deployed; represented by fixtures |
| AWS Audit Manager | Closed to new customers since Apr 30, 2026 | Skipped unless already enabled; Config conformance packs and Backup Audit Manager cover it |

## Teardown

Use this only if a later milestone has created a lab. This scaffold has created nothing. Step 1 is Planned: `make teardown-check` is not a Make target yet. `examples/signed-run/` is not in the repository; it is the planned place to export a future public key, and there is no key to export.

```
1. make teardown-check (Planned): lists resources tagged Project=soc1-itgc-evidence-aws and recent spend; deletes nothing. This Make target does not exist yet.
2. Disable Security Hub CSPM in the lab account and Region(s)
3. Stop the Config recorder; delete the delivery channel and any conformance packs
4. Delete the unused-access analyzer in IAM Access Analyzer
5. AWS Backup: delete recovery points, restore testing plan, report plans and vault (never Vault Lock compliance mode in the lab)
6. Terminate the Milestone 0 EC2 instance; delete EBS volumes, snapshots, AMIs; release Elastic IPs
7. Object Lock bucket: Governance mode, delete every version and delete marker with bypass-governance-retention (needs s3:BypassGovernanceRetention), then delete bucket; lab never uses Compliance mode; cdk destroy won't empty a bucket with locked versions: empty first, then destroy
8. KMS key: export the public key to examples/signed-run/, then schedule deletion (7-day minimum)
9. cdk destroy the evidence plane; confirm CloudFormation stacks gone in every Region used
10. Next day: Cost Explorer filtered by Project=soc1-itgc-evidence-aws; keep the $5 AWS Budgets alert on
```
