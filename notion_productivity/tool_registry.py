import logging 
import re

from langchain_core.tools import StructuredTool

logger = logging.getLogger(__name__)

ALLOWED_TOOLS = {
    "notion": {
        "notion-search": "notion_search",
        "notion-fetch": "notion_fetch",
        "notion-create-pages": "notion_create_pages",
        "notion-update-page": "notion_update_page",
    },

    "gmail": {
        "search_threads": "gmail_search_threads",
        "get_thread": "gmail_get_thread",
        "get_message": "gmail_get_message",
        "list_labels": "gmail_list_labels",
        "create_draft": "gmail_create_draft",
        "send_message": "gmail_send_message",
        "reply": "gmail_reply",
    },

    "calendar": {
        "list_calendars": "calendar_list_calendars",
        "list_events": "calendar_list_events",
        "search_events": "calendar_search_events",
        "get_event": "calendar_get_event",
        "suggest_time": "calendar_suggest_time",
        "create_event": "calendar_create_event",
        "update_event": "calendar_update_event",
        "respond_to_event": "calendar_respond_to_event",
    },
}




def inspect_schema(tool):
    """
    MCP tools can expose their argument schemas as:
    1. Python dictionaries containing JSON Schema.
    2. Pydantic v2 models.
    3. Pydantic v1 models.
    """

    args_schema = tool.args_schema

    if isinstance(args_schema, dict):
        # MCP returned a JSON Schema dictionary.
        schema = args_schema

    elif hasattr(args_schema, "model_json_schema"):
        # Pydantic v2.
        schema = args_schema.model_json_schema()

    elif hasattr(args_schema, "schema"):
        # Pydantic v1.
        schema = args_schema.schema()

    else:
        raise TypeError(
            f"Unsupported schema type for {tool.name}: "
            f"{type(args_schema)}"
        )

    print(f"\n[SCHEMA] {tool.name}")
    print("Schema type:", type(args_schema).__name__)
    print("Top-level type:", schema.get("type"))
    print("Top-level keys:", list(schema.keys()))

    print("\nProperties:")

    properties = schema.get("properties", {})
    required = schema.get("required", [])

    for field, details in properties.items():

        field_type = details.get(
            "type",
            details.get("$ref", "complex"),
        )

        print(
            f"  {field}: "
            f"type={field_type}, "
            f"required={field in required}"
        )

    return schema



def wrap_mcp_tool(mcp_tool, exposed_name):

    async def execute(**kwargs):

        logger.info(
            "[MCP START] %s -> %s",
            exposed_name,
            mcp_tool.name,
        )

        try:
            result = await mcp_tool.ainvoke(kwargs)

            # Check MCP CallToolResult error state.
            if getattr(result, "isError", False):
                raise RuntimeError(
                    f"MCP server returned an error for {exposed_name}: "
                    f"{result}"
                )

            logger.info(
                "[MCP SUCCESS] %s",
                exposed_name,
            )

            return result

        except Exception:
            logger.exception(
                "[MCP FAILURE] %s",
                exposed_name,
            )
            raise

    return StructuredTool.from_function(
        coroutine=execute,
        name=exposed_name,
        description=mcp_tool.description,
        args_schema=mcp_tool.args_schema,
    )


from langchain.mcp import MCPAdapter

async def load_allowed_tools(clients):

    registered_tools = []

    for server_name, client in clients.items():

        print(f"\nConnecting to {server_name}...")

        # Open adapter only for discovery.
        async with MCPAdapter(client) as adapter:

            available_tools = await adapter.list_tools()

            print(
                f"[{server_name.upper()}] "
                f"Discovered {len(available_tools)} tools"
            )

            allowed = ALLOWED_TOOLS[server_name]

            discovered = {
                tool.name: tool
                for tool in available_tools
            }

            for original_name, exposed_name in allowed.items():

                mcp_tool = discovered.get(original_name)

                if not mcp_tool:
                    logger.warning(
                        "Tool not found: %s.%s",
                        server_name,
                        original_name,
                    )
                    continue

                inspect_schema(mcp_tool)

                wrapped = wrap_mcp_tool(
                    mcp_tool,
                    exposed_name,
                )

                registered_tools.append(wrapped)

                print(
                    f"[REGISTERED] {exposed_name}"
                )

        # Adapter context has now exited.
        # Returned MCP tools remain callable.
        print(
            f"[MCP] Discovery completed: {server_name}"
        )

    if not registered_tools:
        raise RuntimeError(
            "No MCP tools were registered."
        )

    return registered_tools
