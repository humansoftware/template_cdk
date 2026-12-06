from aws_cdk import CfnOutput, Stack
from aws_cdk import aws_apigatewayv2 as apigatewayv2
from aws_cdk import aws_apigatewayv2_integrations as apigatewayv2_integrations
from aws_cdk import aws_lambda as lambda_
from constructs import Construct


class ApiStack(Stack):
    """HTTP API in front of the example Lambda function.

    The integration is attached as the API's default integration, so every
    route without an explicit integration hits the Lambda.
    """

    def __init__(
        self,
        scope: Construct,
        construct_id: str,
        *,
        handler: lambda_.IFunction,
        **kwargs,
    ) -> None:
        super().__init__(scope, construct_id, **kwargs)

        integration = apigatewayv2_integrations.HttpLambdaIntegration(
            "LambdaIntegration",
            handler=handler,
        )

        self.api = apigatewayv2.HttpApi(
            self,
            "HttpApi",
            default_integration=integration,
            cors_preflight=apigatewayv2.CorsPreflightOptions(
                allow_origins=["*"],
                allow_methods=[
                    apigatewayv2.CorsHttpMethod.GET,
                    apigatewayv2.CorsHttpMethod.POST,
                    apigatewayv2.CorsHttpMethod.OPTIONS,
                ],
                allow_headers=["*"],
            ),
        )

        CfnOutput(self, "ApiUrl", value=self.api.api_endpoint)
