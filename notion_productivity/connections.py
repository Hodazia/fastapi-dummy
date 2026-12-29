
from fastmcp import Client
from fastmcp.client.auth import OAuth

from config import (
    NOTION_MCP_URL,
    GMAIL_MCP_URL,
    CALENDAR_MCP_URL,
    GOOGLE_CLIENT_ID,
    GOOGLE_CLIENT_SECRET,
)


def create_mcp_clients():

    return {
        "notion": Client(
            NOTION_MCP_URL,
            auth=OAuth(
                client_name="BT Productivity - Notion",
            ),
        ),

        "gmail": Client(
            GMAIL_MCP_URL,
            auth=OAuth(
                client_name="BT Productivity - Gmail",
                client_id=GOOGLE_CLIENT_ID,
                client_secret=GOOGLE_CLIENT_SECRET,
            ),
        ),

        "calendar": Client(
            CALENDAR_MCP_URL,
            auth=OAuth(
                client_name="BT Productivity - Calendar",
                client_id=GOOGLE_CLIENT_ID,
                client_secret=GOOGLE_CLIENT_SECRET,
            ),
        ),
    }
