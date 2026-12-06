# template_cdk

A starting point for creating AWS infrastructure with the AWS CDK (Python).

Everything in this repository is generic: example stacks, a GitHub Actions
deploy pipeline using OIDC, and step-by-step docs for creating an AWS account
and wiring GitHub to it. No project-specific data is included.

## What you get

| Path | What it is |
| --- | --- |
| `app.py` | CDK app entrypoint; instantiates every stack |
| `template_cdk/` | Example stacks: VPC, S3, Lambda, HTTP API, RDS, OIDC bootstrap |
| `cdk.json` | Project config + CDK context (stage, region, GitHub repo) |
| `.github/workflows/deploy.yml` | Deploys on push to `main` using OIDC (no AWS keys) |
| `.github/workflows/synth-check.yml` | Synthesizes on every pull request |
| `docs/` | Setup guides and reference links |

## Documentation

Start here, in order:

1. [docs/aws-account.md](docs/aws-account.md) — create an AWS account, secure it, set a budget
2. [docs/local-setup.md](docs/local-setup.md) — install the CDK toolchain and synth locally
3. [docs/github-oidc.md](docs/github-oidc.md) — connect GitHub Actions to AWS without access keys
4. [docs/common-resources.md](docs/common-resources.md) — how to create common AWS resources with the CDK
5. [docs/documentation.md](docs/documentation.md) — where to find the official docs for every service

## Quickstart

```bash
# 1. toolchain
pip install pipenv
npm install -g aws-cdk
pipenv install --deploy

# 2. synthesize (no AWS account needed)
pipenv run cdk synth

# 3. point the app at your account / GitHub repo, then deploy
pipenv run cdk deploy OidcStack \
  -c account=123456789012 \
  -c region=us-east-1 \
  -c github_owner=your-github-org \
  -c github_repo=template_cdk
```

`OidcStack` is a bootstrap stack: deploy it **once**, manually, with an
administrator. It creates the GitHub OIDC provider and the deploy role that
the workflow assumes. See [docs/github-oidc.md](docs/github-oidc.md).

> **Security warning:** the included OIDC deploy role is granted
> `AdministratorAccess` so the examples can deploy arbitrary resource types.
> Use an isolated learning account with a budget alarm. Replace this policy
> with least-privilege permissions before using the template in production.

After that, set the repository secret `AWS_DEPLOY_ROLE_ARN` (value printed by
the bootstrap stack) and every push to `main` deploys by itself.

## Cost awareness

The example stacks create billable resources: RDS (t3.micro, ~free tier
eligible), Lambda, HTTP API, S3 and a VPC. NAT gateways are **off** by default
because each one costs roughly \$32/month. See
[docs/common-resources.md](docs/common-resources.md#cost) before enabling them.

## Removing everything

Deleting the stacks leaves the S3 bucket (retain policy) and an RDS snapshot
behind on purpose. Delete them explicitly if you want a clean account.
