import aws_cdk as cdk

from template_cdk.api_stack import ApiStack
from template_cdk.constants import DEFAULT_TAGS
from template_cdk.database_stack import DatabaseStack
from template_cdk.lambda_stack import LambdaStack
from template_cdk.network_stack import NetworkStack
from template_cdk.oidc_stack import OidcStack
from template_cdk.storage_stack import StorageStack

app = cdk.App()

# Context values come from cdk.json or the command line:
#   cdk synth -c stage=prod -c github_owner=myorg -c github_repo=myrepo
stage = app.node.try_get_context("stage") or "dev"
github_owner = app.node.try_get_context("github_owner") or "my-org"
github_repo = app.node.try_get_context("github_repo") or "my-repo"

env = cdk.Environment(
    account=app.node.try_get_context("account") or None,
    region=app.node.try_get_context("region") or "us-east-1",
)

# Bootstrap stack: deploy once, manually. See docs/github-oidc.md.
oidc = OidcStack(
    app,
    "OidcStack",
    env=env,
    github_owner=github_owner,
    github_repo=github_repo,
)

network = NetworkStack(app, "NetworkStack", env=env)

storage = StorageStack(app, "StorageStack", env=env)

lambda_stack = LambdaStack(app, "LambdaStack", env=env)

api = ApiStack(app, "ApiStack", env=env, handler=lambda_stack.function)

database = DatabaseStack(
    app,
    "DatabaseStack",
    env=env,
    vpc=network.vpc,
)

for stack in (oidc, network, storage, lambda_stack, api, database):
    cdk.Tags.of(stack).add("Project", DEFAULT_TAGS["Project"])
    cdk.Tags.of(stack).add("Stage", stage)
    cdk.Tags.of(stack).add("ManagedBy", DEFAULT_TAGS["ManagedBy"])

app.synth()
