# Where to find the documentation

## The CDK itself

| What | Link |
| --- | --- |
| CDK Developer Guide | <https://docs.aws.amazon.com/cdk/latest/guide/> |
| CDK API reference (Python) | <https://docs.aws.amazon.com/cdk/api/v2/python/> |
| CDK API reference (TypeScript) | <https://docs.aws.amazon.com/cdk/api/v2/> |
| CDK CLI reference | <https://docs.aws.amazon.com/cdk/latest/guide/cli.html> |
| Constructs library (community) | <https://github.com/cdklabs/cdk-constructs> |
| aws-cdk on PyPI | <https://pypi.org/project/aws-cdk-lib/> |
| CDK examples (AWS samples) | <https://github.com/aws-samples/aws-cdk-examples> |
| Workshop (in-browser, free) | <https://cdkworkshop.com/> |
| CDK patterns collection | <https://github.com/cdkpatterns/serverless-api> |
| Feature flags / migrations | <https://docs.aws.amazon.com/cdk/latest/guide/migrating-version.html> |

Search tip: the API reference is searchable by construct name. For example
`aws_s3.Bucket` shows every property, the default, and the L1 equivalent
(`CfnBucket`) if you need raw CloudFormation.

## AWS services

The service documentation follows a stable pattern:

- <https://docs.aws.amazon.com/> — everything, searchable
- <https://docs.aws.amazon.com/s3/latest/userguide/> — user guides
- <https://docs.aws.amazon.com/cdk/api/v2/python/> — CDK-specific API

| Service | User guide | API reference |
| --- | --- | --- |
| S3 | <https://docs.aws.amazon.com/AmazonS3/latest/userguide/> | <https://docs.aws.amazon.com/AmazonS3/latest/APIReference/> |
| Lambda | <https://docs.aws.amazon.com/lambda/latest/dg/> | <https://docs.aws.amazon.com/lambda/latest/api/> |
| API Gateway (HTTP) | <https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api.html> | <https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-reference.html> |
| DynamoDB | <https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/> | <https://docs.aws.amazon.com/amazondynamodb/latest/APIReference/> |
| RDS | <https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/> | <https://docs.aws.amazon.com/AmazonRDS/latest/APIReference/> |
| EC2 / VPC | <https://docs.aws.amazon.com/vpc/latest/userguide/> | <https://docs.aws.amazon.com/AWSEC2/latest/APIReference/> |
| ECS | <https://docs.aws.amazon.com/AmazonECS/latest/developerguide/> | <https://docs.aws.amazon.com/AmazonECS/latest/APIReference/> |
| CloudFront | <https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/> | <https://docs.aws.amazon.com/cloudfront/latest/APIReference/> |
| Route 53 | <https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/> | <https://docs.aws.amazon.com/Route53/latest/APIReference/> |
| IAM | <https://docs.aws.amazon.com/IAM/latest/UserGuide/> | <https://docs.aws.amazon.com/IAM/latest/APIReference/> |
| CloudWatch | <https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/> | <https://docs.aws.amazon.com/AmazonCloudWatch/latest/APIReference/> |
| Secrets Manager | <https://docs.aws.amazon.com/secretsmanager/latest/userguide/> | <https://docs.aws.amazon.com/secretsmanager/latest/APIReference/> |
| Step Functions | <https://docs.aws.amazon.com/step-functions/latest/dg/> | <https://docs.aws.amazon.com/step-functions/latest/APIReference/> |
| SQS / SNS | <https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/> | <https://docs.aws.amazon.com/AWSSimpleQueueService/latest/APIReference/> |

## Authentication and CI/CD

| Topic | Link |
| --- | --- |
| IAM OIDC provider | <https://docs.aws.amazon.com/iam/latest/UserGuide/id_roles_providers_create_oidc.html> |
| IAM policy variables (OIDC claims) | <https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_variables.html> |
| `configure-aws-credentials` action | <https://github.com/aws-actions/configure-aws-credentials> |
| GitHub OIDC in Actions | <https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect> |
| CDK bootstrap | <https://docs.aws.amazon.com/cdk/latest/guide/bootstrapping.html> |
| AWS CLI reference | <https://docs.aws.amazon.com/cli/latest/reference/> |
| CloudFormation template reference | <https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-template-resource-reference.html> |

## Well-architected guidance

| What | Link |
| --- | --- |
| AWS Well-Architected Framework | <https://aws.amazon.com/architecture/well-architected/> |
| Reliability pillar | <https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/welcome.html> |
| Security pillar | <https://docs.aws.amazon.com/wellarchitected/latest/security-pillar/welcome.html> |
| Cost optimization | <https://docs.aws.amazon.com/wellarchitected/latest/cost-optimization-pillar/welcome.html> |
| Cost calculator | <https://calculator.aws/> |
| AWS Solutions Constructs | <https://docs.aws.amazon.com/solutions/latest/constructs/> |

## Other sources worth bookmarking

- **CDK issues/roadmap**: <https://github.com/aws/aws-cdk/issues> — check an
  issue before working around a construct that seems broken.
- **aws-cdk releases**: <https://github.com/aws/aws-cdk/releases>
- **CDK Discord / community**: the `aws-cdk` topic on the CDK Slack workspace.
- **CloudFormation resource reference** — useful when a construct lacks a
  property: find the L1 (`Cfn*`) class and set the raw property.

## Reading a CDK construct fast

1. Open the API reference and jump to the construct's page.
2. Read the constructor signature: required vs optional properties and their
   defaults are listed there.
3. Check the `L1` counterpart (`CfnBucket`, `CfnFunction`) when you need a
   property the L2 does not expose.
4. Read the source on GitHub (`node_modules/aws-cdk-lib/...` or the
   [aws-cdk-lib repo](https://github.com/aws/aws-cdk/tree/main/packages/aws-cdk-lib))
   when the docs are ambiguous — the source is authoritative.
