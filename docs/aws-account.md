# Creating and securing an AWS account

## 1. Create the account

1. Go to <https://aws.amazon.com/free/> and click **Create a free account**.
2. Choose the **email** of the account root user. Use a dedicated mailbox
   (not a personal one) so that access survives changing jobs or providers.
3. Fill in the contact details, then select a **support plan**:
   - *Developer* — no cost, but support responses are slow and only in English.
   - *Business/Enterprise* — paid, needed for production workloads that need
     fast support.
4. Enable **MFA on the root user** right away. AWS requires it. Prefer an
   hardware key (YubiKey) over SMS; SMS is the weakest option.
5. AWS sends a verification code to the email address. Confirm it.

The account is now usable. You land in the console in the `us-east-1` region
by default — region is a per-resource choice, not an account-wide setting.

Official guide: <https://docs.aws.amazon.com/accounts/latest/userguide/creating-account.html>

## 2. Decide the region before creating resources

Resources are regional and mostly not portable. Pick the region closest to
your users and check what is available there:

- Region table: <https://docs.aws.amazon.com/aws-global-infrastructure/latest/regions/aws-regions.html>
- Pricing by region: <https://aws.amazon.com/pricing/#regions>

> **The repo default is `us-east-1`.** Some services (Lambda, HTTP API, Route 53
> CloudFront) are global or multi-region; everything else — RDS, S3 buckets you
> want in a specific place, EC2 — is regional. S3 buckets created in one
> region are not usable from another region.

## 3. Set a budget alarm (do this before deploying anything)

1. AWS Console → **Billing and Cost Management** → **Budgets**.
2. Create a budget, e.g. **\$10 / month** with an email alert at 80% and 100%.
3. Optionally enable the **Free Tier** view to see what is still covered.

Billing pages can take up to ~24 hours to reflect new resources. A budget is
an alarm, not a hard cap.

## 4. Secure the root user

The root user has unrestricted access and cannot be constrained by IAM
policies. Recommended posture:

- Keep MFA on and store the recovery codes offline.
- Never use the root user for day-to-day work. Create IAM users or, better,
  **IAM Identity Center** users for humans.
- Rotate the root user's access key to "inactive" so it cannot be used by
  accident: IAM → *Security credentials* → deactivate the access key.
- Delete unused access keys and set a credential report in IAM.

Official guide: <https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html>

## 5. Set up human access

Prefer **IAM Identity Center** (AWS SSO) for human access; it avoids
long-lived IAM user access keys:

1. IAM Identity Center → enable it for the account.
2. Create a user for yourself and assign an administrator permission set.
   Use that permission set only for setup and learning; use a narrower one
   for routine work.
3. Add MFA to the user.

Guide: <https://docs.aws.amazon.com/singlesignon/latest/userguide/what-is.html>

## 6. Set up the local AWS CLI

Install AWS CLI v2 using the
[official instructions](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html),
then configure SSO:

```bash
aws configure sso
aws sso login --profile learning
aws sts get-caller-identity --profile learning
```

Never commit `~/.aws/credentials` or any access keys. For CI, use the GitHub
OIDC setup in [github-oidc.md](github-oidc.md), not an IAM user key.

## 7. Configure the CDK CLI

```bash
npm install -g aws-cdk
cdk --version
cdk bootstrap
```

`cdk bootstrap` creates the CDK-managed "bootstrap" stack in the target
account/region (a role, an artifact bucket and an SSM parameter). Every
account+region pair needs it once. You can check what it created with:

```bash
aws cloudformation describe-stacks --stack-name CDKToolkit
```

Official guide: <https://docs.aws.amazon.com/cdk/latest/guide/bootstrapping.html>

## Checklist

- [ ] Account created with a dedicated root email
- [ ] MFA enabled on the root user (hardware key preferred)
- [ ] Region chosen deliberately
- [ ] Budget alarm set
- [ ] Root access key deactivated
- [ ] IAM user / SSO user with MFA created
- [ ] AWS CLI configured, `aws sts get-caller-identity` works
- [ ] `cdk bootstrap` run for the target account+region
