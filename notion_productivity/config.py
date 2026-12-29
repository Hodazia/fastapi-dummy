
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


GMAIL_MCP_URL = (
    "https://gmailmcp.googleapis.com/mcp/v1"
)

CALENDAR_MCP_URL = (
    "https://calendarmcp.googleapis.com/mcp/v1"
)

GOOGLE_CLIENT_ID = os.getenv(
    "GOOGLE_CLIENT_ID"
)

GOOGLE_CLIENT_SECRET = os.getenv(
    "GOOGLE_CLIENT_SECRET"
)

if not GOOGLE_CLIENT_ID:
    raise ValueError("GOOGLE_CLIENT_ID is missing")


# def load_model():

#     return ChatBedrockConverse(
#         model=BEDROCK_MODEL_ID,
#         region_name=AWS_REGION,
#         temperature=0,
#         max_tokens=3000,
#     )
