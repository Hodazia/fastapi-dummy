
import asyncio
import logging

from connections import create_mcp_clients
from tool_registry import load_allowed_tools
from factory import create_productivity_agent
from oauth_compat import install_oauth_compatibility
from langgraph.types import Command

logging.basicConfig(level=logging.INFO)


async def main():

    install_oauth_compatibility()

    # 1. Create three independent MCP clients.
    clients = create_mcp_clients()

    # 2. Discover tools and release discovery sessions.
    tools = await load_allowed_tools(clients)

    print("\nRegistered tools:")

    for tool in tools:
        print(" -", tool.name)

    # 3. Create the agent.
    agent = create_productivity_agent(tools)

    config = {
        "configurable": {
            "thread_id": "local-development-user"
        }
    }

    # Continue with your existing CLI loop here.
    # Keep the same agent and thread ID for approval/resume.

    while True:

            prompt = input("\nYou: ").strip()

            if prompt.lower() in {"exit", "quit"}:
                break

            if not prompt:
                continue

            try:

                result = await agent.ainvoke(
                    {
                        "messages": [
                            {
                                "role": "user",
                                "content": prompt,
                            }
                        ]
                    },
                    config=config,
                )

                interrupts = result.get("__interrupt__", ())

                if interrupts:

                    print("\n[APPROVAL REQUIRED]")

                    for interrupt in interrupts:
                        print(interrupt.value)

                    # This CLI demonstration supports the
                    # application-level approval interrupt.
                    #
                    # MCP server elicitation is a different
                    # interrupt type and must be answered
                    # using its requested response schema.

                    first = interrupts[0].value

                    if isinstance(first, dict) and (
                        first.get("type") == "mcp_elicitation"
                    ):
                        print(
                            "\n[MCP ELICITATION] "
                            "Server requested structured input. "
                            "Connect a trusted approval UI before "
                            "resuming this operation."
                        )
                        continue

                    decision = input(
                        "\nApprove this operation? (yes/no): "
                    ).strip().lower()

                    if decision == "yes":

                        result = await agent.ainvoke(
                            Command(
                                resume={
                                    "decisions": [
                                        {"type": "approve"}
                                    ]
                                }
                            ),
                            config=config,
                        )

                    else:

                        result = await agent.ainvoke(
                            Command(
                                resume={
                                    "decisions": [
                                        {
                                            "type": "reject",
                                            "message": (
                                                "User rejected "
                                                "the operation."
                                            ),
                                        }
                                    ]
                                }
                            ),
                            config=config,
                        )

                if result.get("__interrupt__"):
                    print(
                        "\nOperation is still awaiting "
                        "additional input or approval."
                    )
                    continue

                messages = result.get("messages", [])

                if messages:
                    print("\nAssistant:")
                    print(messages[-1].content)

            except Exception as exc:

                logging.exception(
                    "Agent execution failed"
                )

                print(
                    f"\nAgent error: {exc}"
                )


if __name__ == "__main__":
    asyncio.run(main())
