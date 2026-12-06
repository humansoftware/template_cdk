from aws_cdk import CfnOutput, Stack
from aws_cdk import aws_ec2 as ec2
from constructs import Construct

from .constants import AVAILABILITY_ZONES, VPC_CIDR


class NetworkStack(Stack):
    """Example VPC with public and private subnets.

    NAT gateways are optional on purpose: they cost ~$32/month each and the
    example stacks here do not need outbound internet access from the VPC.
    Enable `nat_gateway=True` when you add resources that require it.
    """

    def __init__(
        self,
        scope: Construct,
        construct_id: str,
        *,
        nat_gateway: bool = False,
        **kwargs,
    ) -> None:
        super().__init__(scope, construct_id, **kwargs)

        self.vpc = ec2.Vpc(
            self,
            "Vpc",
            ip_addresses=ec2.IpAddresses.cidr(VPC_CIDR),
            availability_zones=AVAILABILITY_ZONES,
            nat_gateways=1 if nat_gateway else 0,
            subnet_configuration=[
                ec2.SubnetConfiguration(
                    name="public",
                    subnet_type=ec2.SubnetType.PUBLIC,
                    cidr_mask=24,
                ),
                ec2.SubnetConfiguration(
                    name="private",
                    subnet_type=ec2.SubnetType.PRIVATE_WITH_EGRESS if nat_gateway else ec2.SubnetType.PRIVATE_ISOLATED,
                    cidr_mask=24,
                ),
            ],
            enable_dns_hostnames=True,
            enable_dns_support=True,
        )

        # Free VPC gateway endpoint: lets workloads reach S3 without leaving
        # the AWS network (no NAT gateway needed).
        self.vpc.add_gateway_endpoint(
            "S3Endpoint",
            service=ec2.GatewayVpcEndpointAwsService.S3,
        )

        CfnOutput(self, "VpcId", value=self.vpc.vpc_id)
        CfnOutput(
            self,
            "PublicSubnetIds",
            value=", ".join(subnet.subnet_id for subnet in self.vpc.public_subnets),
        )
        CfnOutput(
            self,
            "PrivateSubnetIds",
            value=", ".join(subnet.subnet_id for subnet in self.vpc.private_subnets),
        )
