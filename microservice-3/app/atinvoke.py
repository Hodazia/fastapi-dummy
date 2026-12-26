import json
import uuid
import boto3

client = boto3.client("bedrock-agentcore", region_name="ap-south-1")

payload = json.dumps({"prompt": "Tell me about country india"}).encode("utf-8")

response = client.invoke_agent_runtime(
    agentRuntimeArn="<arn:yours>",
    runtimeSessionId=str(uuid.uuid4()),  # 33+ chars recommended to keep session context [0.7.3, 0.7.9]
    qualifier="DEFAULT",                  # optional version or endpoint name [0.7.3, 0.7.9]
    payload=payload,
)

# Read streaming/binary response body [0.7.1, 0.7.5]
body = response["response"].read()
print(body.decode("utf-8"))
