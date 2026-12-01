# MKProject

AgentCore project with one harness, `MKMyAssitant`, and a custom addition tool served through an AgentCore Gateway.

## Addition tool: what changed

- **Lambda:** `app/tools/add/` holds a Python handler (`handler.py`), a `pyproject.toml` and unit tests
  (`test_handler.py`). `add(a, b)` returns `{"result": a + b}` and returns an `error` for missing or non-numeric input.
- **Gateway:** `agentcore/agentcore.json` has a gateway `mk-tools` with `AWS_IAM` inbound auth and a Lambda target
  `math` that exposes `add(a, b)`. The harness role can invoke only this gateway (`bedrock-agentcore:InvokeGateway`),
  and the gateway role can invoke only this Lambda (`lambda:InvokeFunction`).
- **Harness:** `app/MKMyAssitant/harness.yaml` attaches the gateway as an `agentcore_gateway` tool and sets
  `allowedTools: ["@mk-tools/math___add"]`. The previous wildcard (`"*"`) is removed, so the agent has no shell or
  file tools. Add entries such as `shell` or `read` if you need them.
- **Prompt:** `app/MKMyAssitant/system-prompt.md` tells the agent to call `math___add` for sums instead of computing
  them itself.
- **Docs:** `app/tools/README.md` covers the test, deploy and invoke commands and how to add more tools.

The agent sees the tool as `math___add` (`<target>___<tool>`).

`harness.yaml` holds the gateway ARN (`agentCoreGateway.gatewayArn`) as a literal, because AWS assigns the gateway ID
when the gateway is created. That is why the first deploy was done in two steps: deploy the gateway, then add its ARN
to `harness.yaml` and deploy again. If the gateway is deleted and recreated, update the ARN from the
`ApplicationGatewayMkToolsArnOutput` stack output.

## Verification status

- Unit tests pass (5).
- A direct MCP `tools/call` through the gateway returned 42 for 17 + 25 and 2.25 for 3.5 + -1.25, and rejected a
  string input.
- The end-to-end agent call is not verified. Invoking the harness fails with `AccessDeniedException` because the
  account has no access to the configured Bedrock model (`global.anthropic.claude-sonnet-5-5`, an AWS Marketplace
  subscription issue). Enable the model or change `model.bedrockModelConfig.modelId` in `harness.yaml`, then run the
  agent command below.

## Commands

```bash
# unit tests
cd app/tools/add && uv run --no-project --python 3.12 --with pytest pytest -q

# build and deploy
agentcore build
agentcore deploy

# call the tool through the gateway
agentcore invoke --gateway mk-tools --path mcp --method POST \
  --payload '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"math___add","arguments":{"a":17,"b":25}}}'

# call it through the agent
agentcore invoke --harness MKMyAssitant --prompt "What is 17 + 25?"
```

## Clean up

`agentcore remove` edits the project files only. The AWS resources are deleted by the `agentcore deploy` that follows
it.

### Remove only the addition tool

1. Delete the `mk-tools` entry from `tools` in `app/MKMyAssitant/harness.yaml` and change `allowedTools` back to
   what you want (for example `["*"]`).
2. Remove the gateway and its target:
   ```bash
   agentcore remove gateway-target --gateway mk-tools --name math
   agentcore remove gateway --name mk-tools
   ```
3. Deploy to delete the gateway, target and Lambda from AWS:
   ```bash
   agentcore deploy
   ```
4. Optionally delete `app/tools/add/` and revert `system-prompt.md`.

Do step 1 before the deploy. Otherwise the harness still points at a gateway that no longer exists.

### Remove everything

```bash
agentcore remove all --yes
agentcore deploy --yes
```

The deploy deletes the `AgentCore-MKProject-default` CloudFormation stack (harness, memory, gateway, Lambda and
roles). Afterwards, check that nothing is left:

```bash
aws cloudformation describe-stacks --stack-name AgentCore-MKProject-default --region us-east-1
```

An error saying the stack does not exist means it is gone.

These steps do not remove:

- the CDK bootstrap stack (`CDKToolkit`) and its S3 bucket, which are shared by other CDK projects in the account
- CloudWatch log groups created for the Lambda and harness, which you can delete in CloudWatch Logs
- local files such as `agentcore/cdk/cdk.out` and `agentcore/cdk/node_modules`
