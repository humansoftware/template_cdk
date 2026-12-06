from aws_cdk import CfnOutput, RemovalPolicy, Stack
from aws_cdk import aws_s3 as s3
from constructs import Construct


class StorageStack(Stack):
    """Example S3 bucket with a safe default posture.

    - block all public access
    - SSE-S3 encryption (upgrade to SSE-KMS if the bucket holds sensitive data)
    - versioning enabled
    - TLS-only access enforced through a bucket policy
    """

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        self.bucket = s3.Bucket(
            self,
            "Bucket",
            encryption=s3.BucketEncryption.S3_MANAGED,
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            versioned=True,
            enforce_ssl=True,
            removal_policy=RemovalPolicy.RETAIN,
        )

        CfnOutput(self, "BucketName", value=self.bucket.bucket_name)
