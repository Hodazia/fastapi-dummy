
import os
from dotenv import load_dotenv
from langchain_aws import ChatBedrockConverse

load_dotenv()

AWS_REGION = os.getenv("AWS_REGION", "ap-south-1")

BEDROCK_MODEL_ID = os.getenv(
    "BEDROCK_MODEL_ID",
    "apac.amazon.nova-lite-v1:0"
)

NOTION_MCP_URL = os.getenv(
    "NOTION_MCP_URL",
    "https://mcp.notion.com/mcp"
)


def load_model():

    return ChatBedrockConverse(
        model=BEDROCK_MODEL_ID,
        region_name=AWS_REGION,
        temperature=0,
        max_tokens=3000,
    )
