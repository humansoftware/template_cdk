from aws_cdk import CfnOutput, Stack
from aws_cdk import aws_iam as iam
from constructs import Construct


class OidcStack(Stack):
    """Bootstrap stack: GitHub Actions OIDC provider + deploy role.

    Deploy this ONCE, manually, with administrator credentials. After that,
    GitHub Actions can assume the role without any long-lived AWS keys, and
    the AWS_ACCESS_KEY_ID / AWS_SECRET_ACCESS_KEY secrets become unnecessary.

    The provider and the role are created in the same account that hosts the
    stacks, which is why this stack cannot be deployed by GitHub Actions the
    first time (chicken-and-egg problem).
    """

    def __init__(
        self,
        scope: Construct,
        construct_id: str,
        *,
        github_owner: str,
        github_repo: str,
        **kwargs,
    ) -> None:
        super().__init__(scope, construct_id, **kwargs)

        provider = iam.CfnOIDCProvider(
            self,
            "GitHubOidcProvider",
            url="https://token.actions.githubusercontent.com",
            client_id_list=["sts.amazonaws.com"],
            # AWS now rotates the GitHub CA automatically; an empty list is
            # accepted and avoids pinning a stale thumbprint.
            thumbprint_list=[],
        )

        self.deploy_role = iam.Role(
            self,
            "GitHubDeployRole",
            assumed_by=iam.WebIdentityPrincipal(
                provider.attr_arn,
                conditions={
                    "StringLike": {
                        "token.actions.githubusercontent.com:sub": [
                            f"repo:{github_owner}/{github_repo}:*",
                        ],
                        "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
                    }
                },
            ),
            description="Role assumed by GitHub Actions to deploy this CDK app",
        )

        # Broad by design so this generic template can create arbitrary
        # resource types. Restrict this policy before using the role for
        # production workloads; see docs/github-oidc.md.
        self.deploy_role.add_managed_policy(
            iam.ManagedPolicy.from_aws_managed_policy_name("AdministratorAccess")
        )

        CfnOutput(
            self,
            "ProviderArn",
            value=provider.attr_arn,
            description="OIDC provider ARN (already created — no action needed)",
        )
        CfnOutput(
            self,
            "DeployRoleArn",
            value=self.deploy_role.role_arn,
            description="Paste this into the GitHub secret AWS_DEPLOY_ROLE_ARN",
        )
