# Connecting GitHub Actions to AWS (OIDC, no access keys)

GitHub Actions can authenticate to AWS with **OIDC**: GitHub issues a
short-lived signed token, AWS trusts GitHub's OIDC provider and exchanges the
token for temporary credentials (typically 1 hour).

Why bother: there are **no AWS access keys in GitHub secrets** to leak,
rotate or accidentally print in a log.

Official guide: <https://docs.aws.amazon.com/iam/latest/UserGuide/id_roles_providers_create_oidc.html>

## How the flow works

```mermaid
sequenceDiagram
    participant GH as GitHub Actions
    participant AWS as AWS IAM
    participant CDK as CDK deploy
    GH->>GH: requests OIDC token (id-token: write)
    GH->>AWS: AssumeRoleWithWebIdentity(token)
    AWS->>AWS: verifies signature + repo/subject claim
    AWS-->>GH: temporary STS credentials
    GH->>CDK: cdk deploy using temporary creds
```

## Step 1 — bootstrap the provider and the role

The provider and the role must exist **before** the workflow runs, so this is
a one-time manual step with an administrator account.

Option A — use the bootstrap stack in this repo:

```bash
pipenv run cdk deploy OidcStack \
  -c account=<ACCOUNT_ID> \
  -c region=us-east-1 \
  -c github_owner=<YOUR_GITHUB_ORG_OR_USER> \
  -c github_repo=<THIS_REPO_NAME>
```

The template stack attaches `AdministratorAccess` so arbitrary example stacks
can deploy without knowing in advance which AWS services they will create.
That is deliberately broad and is **not appropriate for production**. Use an
isolated learning account with a budget alarm; before production, replace it
with a least-privilege policy for the resources this app actually manages.
It creates:


Option B — create them by hand in the console:

1. IAM → **Identity providers** → **Identity provider** → **Add provider** →
   **OIDC**. URL: `https://token.actions.githubusercontent.com`,
   Audience: `sts.amazonaws.com`, thumbprint: leave empty.
2. IAM → **Roles** → **Create role** → *Custom trust policy* → paste:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Federated": "arn:aws:iam::<ACCOUNT_ID>:oidc-provider/token.actions.githubusercontent.com"
      },
      "Action": "sts:AssumeRoleWithWebIdentity",
      "Condition": {
        "StringEquals": {
          "token.actions.githubusercontent.com:aud": "sts.amazonaws.com"
        },
        "StringLike": {
          "token.actions.githubusercontent.com:sub": "repo:<OWNER>/<REPO>:*"
        }
      }
    }
  ]
}
```
3. Attach permissions to the role. The JSON above is only the **trust
   policy**; it does not grant deployment permissions. For a learning account,
   attaching `AdministratorAccess` makes the example deployable, but grants
   the role full account access. Replace it with a least-privilege policy
   before using the role in production.

## Step 2 — narrow the trust condition (recommended)

`repo:<owner>/<repo>:*` allows every branch and workflow of that repo. To
restrict to one branch and one workflow:

```json
"StringLike": {
  "token.actions.githubusercontent.com:sub": "repo:<OWNER>/<REPO>:ref:refs/heads/main"
},
"StringEquals": {
  "token.actions.githubusercontent.com:aud": "sts.amazonaws.com"
}
```

Note the `sub` claim format: `repo:owner/repo:ref:refs/heads/main` for a
branch, `repo:owner/repo:pull_request` for a pull request,
`repo:owner/repo:environment:production` for a deployment environment.

## Step 3 — add the secret to GitHub

1. Repo → **Settings** → **Secrets and variables** → **Actions** →
   **New repository secret**.
2. Name: `AWS_DEPLOY_ROLE_ARN`
3. Value: the role ARN printed by the bootstrap stack
   (`arn:aws:iam::<ACCOUNT_ID>:role/GitHubDeployRole`).
4. If you use GitHub **Environments**, create a `production` environment
   (Settings → Environments), add the same secret there, and protect it with
   required reviewers. The workflow in this repo references that environment.

There is **no** need for `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY` secrets.

## Step 4 — grant the workflow the permission to mint a token

The workflow already requests it:

```yaml
permissions:
  id-token: write   # required
  contents: read
```

If your org restricts the default token permissions, add a repository →
**Settings** → **Actions** → **Workflow permissions** policy, or set it per
workflow.

## Step 5 — check the setup

Push to `main` and watch the **Deploy CDK Stacks** run. Verify the role was
assumed by checking the CloudTrail event, or simply confirm the stack status:

```bash
aws cloudformation describe-stacks --stack-name NetworkStack
```

## Manual approval before deploying

To require a human click before touching AWS, add a GitHub **environment**
with required reviewers (Step 3) — the workflow already declares
`environment: production`, so protected environments work out of the box.

## Troubleshooting

| Symptom | Cause | Fix |
| --- | --- | --- |
| `Could not load credentials` | role not assumed yet, or secret name mismatch | check the secret name and the role ARN |
| `Not authorized to perform sts:AssumeRoleWithWebIdentity` | trust policy `sub` doesn't match | the `sub` must be `repo:owner/repo:...` exactly |
| `invalid OIDC provider` / thumbprint error | stale thumbprint | recreate the provider with an empty thumbprint list |
| `Cannot perform AssumeRole` from local | local CLI has no OIDC token | local deploys use your own IAM credentials — that is expected |
| Workflow can't see the secret | secret added to the wrong repo or environment | secrets are per-repository; environments need their own copy |

## Reference

- AWS: <https://docs.aws.amazon.com/iam/latest/UserGuide/id_roles_providers_create_oidc.html>
- AWS policy variables for OIDC claims: <https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_variables.html#context_keys-available-to-all-iam-policies>
- GitHub OIDC: <https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect>
- `aws-actions/configure-aws-credentials`: <https://github.com/aws-actions/configure-aws-credentials>
