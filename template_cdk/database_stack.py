from aws_cdk import CfnOutput, Duration, RemovalPolicy, Stack
from aws_cdk import aws_ec2 as ec2
from aws_cdk import aws_rds as rds
from constructs import Construct

from .constants import VPC_CIDR


class DatabaseStack(Stack):
    """Example managed PostgreSQL instance.

    - not publicly accessible
    - credentials stored in Secrets Manager (rotation disabled by default)
    - deletion protection on, snapshot retained on stack destroy
    """

    def __init__(
        self,
        scope: Construct,
        construct_id: str,
        *,
        vpc: ec2.IVpc,
        vpc_security_group_ingress: ec2.Peer | None = None,
        **kwargs,
    ) -> None:
        super().__init__(scope, construct_id, **kwargs)

        security_group = ec2.SecurityGroup(
            self,
            "DatabaseSecurityGroup",
            vpc=vpc,
            allow_all_outbound=True,
            description="PostgreSQL access for the application tier",
        )
        security_group.add_ingress_rule(
            peer=vpc_security_group_ingress or ec2.Peer.ipv4(VPC_CIDR),
            connection=ec2.Port.tcp(5432),
            description="PostgreSQL",
        )

        self.database = rds.DatabaseInstance(
            self,
            "Database",
            engine=rds.DatabaseInstanceEngine.postgres(
                version=rds.PostgresEngineVersion.VER_16_1
            ),
            instance_type=ec2.InstanceType.of(
                ec2.InstanceClass.T3, ec2.InstanceSize.MICRO
            ),
            vpc=vpc,
            vpc_subnets=ec2.SubnetSelection(
                subnet_type=ec2.SubnetType.PRIVATE_ISOLATED,
            ),
            security_groups=[security_group],
            publicly_accessible=False,
            credentials=rds.Credentials.from_generated_secret("dbadmin"),
            allocated_storage=20,
            max_allocated_storage=100,
            storage_encrypted=True,
            backup_retention=Duration.days(7),
            deletion_protection=True,
            removal_policy=RemovalPolicy.SNAPSHOT,
            cloudwatch_logs_exports=["postgresql"],
        )

        CfnOutput(
            self, "DatabaseEndpoint", value=self.database.db_instance_endpoint_address
        )
        CfnOutput(self, "DatabaseName", value=self.database.instance_identifier)
