
import asyncio
import logging

from fastmcp import Client
from fastmcp.client.auth import OAuth
from langchain.mcp import MCPAdapter

from config import NOTION_MCP_URL
from agent import create_bedrock_agent,AgentDebugHandler

debug_handler = AgentDebugHandler()


logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)


async def run_agent():

    notion_auth = OAuth(
        client_name="Notion Productivity Agent"
    )

    notion_client = Client(
        NOTION_MCP_URL,
        auth=notion_auth
    )

    async with MCPAdapter(notion_client) as adapter:

        # Discover all tools from Notion.
        mcp_tools = await adapter.list_tools()

        print("\nDiscovered Notion MCP tools:")

        for tool in mcp_tools:
            print(f"- {tool.name}")

        # Register only the tools allowed by our agent.
        agent = create_bedrock_agent(mcp_tools)

        print("\nNotion Productivity Agent is ready.")
        print("Type exit to stop.\n")

        messages = []

        while True:

            prompt = input("You: ").strip()

            if prompt.lower() in {"exit", "quit"}:
                break

            if not prompt:
                continue

            messages.append({
                "role": "user",
                "content": prompt
            })

            try:

                result = await agent.ainvoke({
                    "messages": messages},
                    config={
                        "callbacks": [debug_handler],
                        "recursion_limit":10
                    }
                )

                messages = result["messages"]

                final_message = messages[-1]

                print("\nAssistant:")
                print(final_message.content)
                print()

            except Exception:

                # Do not silently lose the conversation state
                # when an invocation fails.
                messages.pop()

                logger.exception(
                    "Agent invocation failed"
                )

                print(
                    "\nRequest failed. Check the application logs.\n"
                )


if __name__ == "__main__":
    asyncio.run(run_agent())
