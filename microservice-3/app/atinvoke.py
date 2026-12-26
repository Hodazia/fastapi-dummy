"""Invoke a deployed Bedrock AgentCore Runtime.

Usage:
    export BEDROCK_AGENT_RUNTIME_ARN="$(agentcore status --json | jq -r '.resources[0].arn')"
    python app/atinvoke.py
"""

import json
import os
import uuid

import boto3

REGION = os.getenv("AWS_REGION", "ap-south-1")
# AGENT_RUNTIME_ARN = os.getenv("BEDROCK_AGENT_RUNTIME_ARN")

# if not AGENT_RUNTIME_ARN:
#     raise SystemExit(
#         "Set BEDROCK_AGENT_RUNTIME_ARN first (run `agentcore status` in SimpleBedrockAgent)."
#     )

client = boto3.client("bedrock-agentcore", region_name=REGION)

payload = json.dumps({"prompt": "Tell me about country india"}).encode("utf-8")

response = client.invoke_agent_runtime(
    agentRuntimeArn="arn:aws:bedrock-agentcore:ap-south-1:941377154442:runtime/SimpleBedrockAgent_default_agent-lOmHCsC05o",
    runtimeSessionId=str(uuid.uuid4()),  # 36 chars; 33+ recommended to keep session context
    qualifier="DEFAULT",                  # optional version or endpoint name
    payload=payload,
)

# The response body is a stream; HTTP protocol returns one or more JSON chunks.
body = response["response"].read().decode("utf-8")
for chunk in body.strip().splitlines():
    try:
        event = json.loads(chunk)
    except json.JSONDecodeError:
        print(chunk)
        continue
    print(event.get("response", event))
