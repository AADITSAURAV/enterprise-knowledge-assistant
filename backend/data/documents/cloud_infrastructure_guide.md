# Cloud Infrastructure Guide

## Production Environment
Production workloads run on a multi-region AWS deployment, with the primary region in eu-central-1 (Frankfurt) and a failover region in eu-west-1 (Ireland). All production infrastructure is provisioned via Terraform and version-controlled in the infra-as-code repository.

## Access Control
Access to production AWS accounts requires SSO authentication through the company identity provider, combined with mandatory multi-factor authentication. Direct IAM user credentials are disabled for all production accounts; all access is granted through time-limited role assumption.

## Deployment Process
All deployments to production go through the CI/CD pipeline and require two approvals: one from the owning engineering team and one from the platform team. Deployments are automatically rolled back if error rates exceed 2% within 10 minutes of release.

## Data Residency
Customer data for EU-based clients is stored exclusively within EU data centers to comply with GDPR requirements. Data residency requirements are enforced at the infrastructure level using AWS region restrictions and validated during quarterly compliance audits.

## Monitoring and Alerting
All production services are monitored via Datadog, with on-call alerting configured through PagerDuty. Any service experiencing latency above the defined SLO for more than 5 minutes triggers an automatic page to the on-call engineer.
