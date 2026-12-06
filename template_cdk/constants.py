"""Shared, non-secret values for the template stacks.

Everything here is committed to a public repository: never put account IDs,
secrets, real hostnames or customer data in this file. Use CDK context
(`cdk.json` / `-c key=value`) or environment variables for anything
environment-specific.
"""

PROJECT_NAME = "template-cdk"

# Availability Zones used by the example VPC. Adjust per region if you
# deploy outside us-east-1 (see docs/common-resources.md).
AVAILABILITY_ZONES = ["us-east-1a", "us-east-1b"]

# CIDR for the example VPC.
VPC_CIDR = "10.20.0.0/16"

# Default tags applied to every stack resource.
DEFAULT_TAGS = {
    "Project": PROJECT_NAME,
    "ManagedBy": "cdk",
}
