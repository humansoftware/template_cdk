# Creating common AWS resources with the CDK

Every snippet below is plain CDK v2 Python. Copy a file into
`template_cdk/`, instantiate the stack in `app.py`, and deploy.

Where to read the official API reference for each service:
<https://docs.aws.amazon.com/cdk/api/v2/python/>

## The shape of a stack

```python
from aws_cdk import Stack
from aws_cdk import aws_s3 as s3
from constructs import Construct


class StorageStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        self.bucket = s3.Bucket(self, "Bucket", ...)
```

Rules of thumb:

- One stack per environment boundary or per lifecycle (prod vs dev).
- `app.py` wires stacks together; stacks never import each other's modules.
- Construct IDs are stable strings — renaming one replaces the resource.
  Use `override_logical_id` or an explicit `logical_id` to keep IDs stable.
- Tag everything: `cdk.Tags.of(stack).add("Project", "my-project")`.

## S3 bucket

```python
self.bucket = s3.Bucket(
    self,
    "Bucket",
    encryption=s3.BucketEncryption.S3_MANAGED,        # or S3_MANAGED_KMS
    block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
    versioned=True,
    enforce_ssl=True,
    removal_policy=RemovalPolicy.RETAIN,
)
```

- `RemovalPolicy.RETAIN` keeps data on stack deletion; `DESTROY` deletes it.
- `enforce_ssl=True` adds a bucket policy denying non-TLS requests.
- Grant access with `bucket.grant_read(role)` instead of writing policies.
- Cost: storage only, plus request fees. A lifecycle rule should move
  objects to Glacier and expire old versions.

Docs: <https://docs.aws.amazon.com/cdk/api/v2/python/#aws-cdk-lib.aws_s3.Bucket>

## Lambda function

```python
self.function = lambda_.Function(
    self,
    "Function",
    runtime=lambda_.Runtime.PYTHON_3_12,
    handler="index.handler",
    code=lambda_.Code.from_asset("lambda"),          # a directory with your code
    timeout=Duration.seconds(30),
    memory_size=256,
    environment={"TABLE_NAME": table.table_name},
)
```

- `from_asset` bundles a directory; `from_inline` is fine for a few lines.
- Dependencies: `pip install` them into the asset directory, or use a
  Lambda-compatible container image.
- Grant the function access with `table.grant_read_write_data(self.function)`.
- Cost: free tier includes 1M requests/month and 400 GB-seconds; then
  \$0.0000166667 per GB-second.

Docs: <https://docs.aws.amazon.com/cdk/api/v2/python/#aws-cdk-lib.aws_lambda.Function>

## HTTP API in front of Lambda

```python
integration = apigatewayv2_integrations.HttpLambdaIntegration(
    "Integration", handler=function
)
self.api = apigatewayv2.HttpApi(
    self, "HttpApi", default_integration=integration
)
```

- HTTP API (v2) is cheaper and simpler than REST API; use REST API only for
  features HTTP API lacks (resource policies, caching, usage plans).
- Cost: \$1.00 per million requests, plus Lambda.

Docs: <https://docs.aws.amazon.com/cdk/api/v2/python/#aws-cdk-lib.aws_apigatewayv2.HttpApi>

## DynamoDB table

```python
self.table = dynamodb.Table(
    self,
    "Table",
    partition_key=dynamodb.Attribute(name="id", type=dynamodb.AttributeType.STRING),
    billing_mode=dynamodb.BillingMode.PAY_PER_REQUEST,
    point_in_time_recovery=True,
    removal_policy=RemovalPolicy.DESTROY,
)
```

- `PAY_PER_REQUEST` (on-demand) avoids capacity planning but can get expensive
  on a spike; `PROVISIONED` with autoscaling is cheaper for steady traffic.
- Enable PITR for anything you cannot rebuild.

Docs: <https://docs.aws.amazon.com/cdk/api/v2/python/#aws-cdk-lib.aws_dynamodb.Table>

## RDS PostgreSQL

```python
self.database = rds.DatabaseInstance(
    self,
    "Database",
    engine=rds.DatabaseInstanceEngine.postgres(
        version=rds.PostgresEngineVersion.VER_16_1),
    instance_type=ec2.InstanceType.of(
        ec2.InstanceClass.T3, ec2.InstanceSize.MICRO),
    vpc=vpc,
    security_groups=[sg],
    publicly_accessible=False,
    credentials=rds.Credentials.from_generated_secret("dbadmin"),
    allocated_storage=20,
    storage_encrypted=True,
    deletion_protection=True,
    removal_policy=RemovalPolicy.SNAPSHOT,
)
```

- Never set `publicly_accessible=True` for a database.
- `deletion_protection=True` blocks stack deletion until you turn it off.
- `RemovalPolicy.SNAPSHOT` leaves a snapshot; `DESTROY` deletes the instance
  but keeps the final snapshot depending on `final_snapshot_identifier`.
- Cost: an RDS instance runs 24/7 — the t3.micro is free-tier eligible but
  not free forever, and the free tier expired for many accounts.

Docs: <https://docs.aws.amazon.com/cdk/api/v2/python/#aws-cdk-lib.aws_rds.DatabaseInstance>

## VPC, subnets and security groups

```python
self.vpc = ec2.Vpc(
    self,
    "Vpc",
    ip_addresses=ec2.IpAddresses.cidr("10.20.0.0/16"),
    max_azs=2,
    nat_gateways=1,
    subnet_configuration=[
        ec2.SubnetConfiguration(name="public", subnet_type=ec2.SubnetType.PUBLIC, cidr_mask=24),
        ec2.SubnetConfiguration(name="private", subnet_type=ec2.SubnetType.PRIVATE_WITH_EGRESS, cidr_mask=24),
    ],
)

self.sg = ec2.SecurityGroup(self, "Sg", vpc=self.vpc, allow_all_outbound=False)
self.sg.add_ingress_rule(
    peer=ec2.Peer.ipv4("10.0.0.0/8"),
    connection=ec2.Port.tcp(5432),
)
```

- Public subnets have an internet gateway route; private ones do not.
- `nat_gateways=1` costs roughly \$32/month per gateway — the example in this
  repo disables it by default.
- Reference security groups instead of CIDR ranges where you can.
- For load-balanced services, use `ec2.ApplicationLoadBalancer` +
  `aws_elasticloadbalancingv2` targets; for a single service, keep it simple.

Docs: <https://docs.aws.amazon.com/cdk/api/v2/python/#aws-cdk-lib.aws_ec2.Vpc>

## ECS Fargate service behind an ALB

```python
cluster = ecs.Cluster(self, "Cluster", vpc=vpc)

application = ecs_patterns.ApplicationLoadBalancedFargateService(
    self, "AlbService",
    cluster=cluster,
    desired_count=1,
    public_load_balancer=True,
    task_image_options=ecs.FargateTaskImageOptions(
        image=ecs.ContainerImage.from_asset("app"),
        container_port=8080,
    ),
)
```

- Fargate charges per vCPU/GB-second of task runtime; a small service runs a
  few dollars a month.
- `public_load_balancer=True` needs the VPC to have public subnets.

Docs: <https://docs.aws.amazon.com/cdk/api/v2/python/#aws-cdk-lib.aws_ecs_patterns.ApplicationLoadBalancedFargateService>

## Static site: S3 + CloudFront + ACM

```python
bucket = s3.Bucket(
    self, "SiteBucket",
    block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
)
distribution = cloudfront.Distribution(
    self,
    "Distribution",
    default_behavior=cloudfront.BehaviorOptions(
        origin=origins.S3Origin(bucket),
        viewer_protocol_policy=cloudfront.ViewerProtocolPolicy.REDIRECT_TO_HTTPS,
    ),
    certificate=cert,  # ACM certificate created with DNS validation in us-east-1
    domain_names=["example.com"],
)
```

- The bucket stays private; CloudFront reads it through OAI.
- The ACM certificate must live in **us-east-1** to be used by CloudFront.
- Cost: CloudFront is cheap at low traffic; ACM is free.

Docs: <https://docs.aws.amazon.com/cdk/api/v2/python/#aws-cdk-lib.aws_cloudfront.Distribution>

## Route 53 record and certificate

```python
zone = route53.PublicHostedZone(self, "Zone", zone_name="example.com")
record = zone.add_txt("www.example.com", "192.0.2.1")
```

- Hosted zones are global and billed per zone.
- Use `HostedZone.from_lookup()` only if the zone already exists.

Docs: <https://docs.aws.amazon.com/cdk/api/v2/python/#aws-cdk-lib.aws_route53.PublicHostedZone>

## Secrets and parameters

```python
secret = secretsmanager.Secret(self, "ApiSecret", secret_name="prod/api-secret")
parameter = ssm.StringParameter(self, "Config", parameter_name="/prod/config")
```

- Never pass a plaintext secret to a CDK construct: it ends up in the
  synthesized template and in git history.
- Use `Secret.from_secret_name_v2()` to reference a secret that already exists.

Docs: <https://docs.aws.amazon.com/cdk/api/v2/python/#aws-cdk-lib.aws_secretsmanager.Secret>

## CI/CD pipeline as a CDK resource

```python
pipeline = pipelines.CodePipeline(
    self, "Pipeline",
    cross_account_keys=False,
    pipeline_name="my-app",
)
source = pipelines.GitHubSource("Source", repo=..., branch="main",
                                github_token=secrets.SecretsManagerSecret.from_secrets_manager(...))
```

- Managing the pipeline in the same repo that deploys it creates a bootstrap
  problem; a common pattern is a separate `cdk-pipelines` repo.
- `cross_account_keys=False` avoids per-account KMS keys.

Docs: <https://docs.aws.amazon.com/cdk/api/v2/python/#aws-cdk-lib.aws_codepipelines>

## Cross-account references

```python
from aws_cdk import Stack, Stage

class ExistingStack(Stage):
    ...
```

- For shared services, use `Stage` classes and `Stage` deployments, or
  `Fn.import_value` for exported outputs.
- Cross-account roles need an explicit trust policy on the other side.

Docs: <https://docs.aws.amazon.com/cdk/latest/guide/stages.html>

## Cost {#cost}

| Resource | Rough cost |
| --- | --- |
| NAT gateway | ~\$32/month each |
| RDS t3.micro | ~\$15/month (storage extra) |
| ALB | ~\$16/month |
| Lambda | free tier, then per GB-second |
| HTTP API | \$1 per million requests |
| S3 / Route 53 | per storage / per hosted zone |
| CloudWatch Logs | \$0.50/GB ingested |

Pricing calculator: <https://calculator.aws/>
