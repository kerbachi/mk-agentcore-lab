# Custom tools

Tools live behind the `mk-tools` AgentCore Gateway (`agentcore/agentcore.json` > `agentCoreGateways`). The gateway uses
`AWS_IAM` inbound auth, and `MKMyAssitant` calls it with its execution role.

| Gateway target | Tool | Code |
|---|---|---|
| `math` | `add(a, b)` returns `{"result": a + b}` | `app/tools/add/handler.py` |

The agent sees the tool as `math___add` (`<target>___<tool>`).

## Test and deploy

```bash
# unit tests
cd app/tools/add && uv run --no-project --python 3.12 --with pytest pytest -q

# deploy
agentcore deploy

# call the tool through the gateway
agentcore invoke --gateway mk-tools --path mcp --method POST \
  --payload '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"math___add","arguments":{"a":17,"b":25}}}'

# call it through the agent
agentcore invoke --harness MKMyAssitant --prompt "What is 17 + 25?"
```

## Add another tool

Add another entry to `toolDefinitions` of the `math` target (same Lambda, dispatch on the tool name in the handler),
or add a new target. Then add the tool to `allowedTools` in `app/MKMyAssitant/harness.yaml`, for example
`@mk-tools/math___subtract`. `allowedTools` is an explicit list; the agent can only call tools named there.

## Gateway ARN

`harness.yaml` holds the gateway ARN (`agentCoreGateway.gatewayArn`) because AWS assigns the gateway ID at creation.
If the gateway is ever deleted and recreated, update the ARN from the `ApplicationGatewayMkToolsArnOutput` stack output.
