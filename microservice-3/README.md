# microservice-3 — Bedrock AgentCore Runtime (LangChain)

Two agent implementations live here:

- `SimpleBedrockAgent/` — the CDK-managed AgentCore CLI project (`agentcore.json`,
  `aws-targets.json`, `agentcore/cdk/`). This is the one deployed to
  `ap-south-1` in account `941377154442`.
- `app/` — standalone prototype (`main.py`, `agent2.py`, `agnt.py`, `tools.py`,
  `atinvoke.py`). Not an AgentCore CLI project; deploy it by creating an
  `agentcore/` config or by packaging `app/` as a CodeZip runtime.

## Model / region (important)

The deployment target is **ap-south-1 (Mumbai)**. Nova models there require a
cross-region inference profile:

```
BEDROCK_MODEL_ID=apac.amazon.nova-lite-v1:0
```

Calling `amazon.nova-lite-v1:0` directly in `ap-south-1` fails with
`ValidationException: Invocation of model ID amazon.nova-lite-v1:0 with
on-demand throughput isn't supported`. `global.amazon.nova-lite-v1:0` and
`ap.amazon.nova-lite-v1:0` are invalid model identifiers in this account.

## Deploy `SimpleBedrockAgent`

```bash
cd SimpleBedrockAgent
agentcore build
agentcore deploy
agentcore status
agentcore invoke --runtime agent --payload '{"prompt":"What is 2 plus 3?"}'
```

If CloudFormation still lists a runtime that no longer exists in the
AgentCore control plane, delete the stale stack first:

```bash
aws cloudformation delete-stack --stack-name AgentCore-SimpleBedrockAgent-default --region ap-south-1
aws cloudformation wait stack-delete-complete --stack-name AgentCore-SimpleBedrockAgent-default --region ap-south-1
agentcore deploy
```

## Local dev

```bash
cd SimpleBedrockAgent
agentcore dev
agentcore invoke --runtime agent --local --payload '{"prompt":"What is 2 plus 3?"}'
```

## Direct boto3 invoke

```bash
export BEDROCK_AGENT_RUNTIME_ARN="$(cd SimpleBedrockAgent && agentcore status --json | jq -r '.resources[0].arn')"
python app/atinvoke.py
```
