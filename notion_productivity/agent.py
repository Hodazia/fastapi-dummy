
import re
import logging

from langchain.agents import create_agent
from langchain_aws import ChatBedrockConverse
from langchain_core.tools import StructuredTool

from config import AWS_REGION, BEDROCK_MODEL_ID


logger = logging.getLogger(__name__)


# Only expose the Notion operations this productivity agent needs.
ALLOWED_NOTION_TOOLS = {
    "notion-search",
    "notion-fetch",
    "notion-get-context",
    "notion-memory-search",
    "notion-create-pages",
    "notion-update-page",
}


SYSTEM_PROMPT = """
You are a Notion Productivity Agent.

You have access to the user's REAL Notion workspace
through official Notion MCP tools.

You must execute requested operations using tools.
Never merely generate JSON describing a tool call.

CRITICAL TOOL EXECUTION RULES:

1. Never output MCP tool arguments as JSON in your final
   response.
2. Never pretend that a tool was executed.
3. Never invent page IDs, workspace IDs, page content,
   or URLs.
4. If a user requests editing an existing page, NEVER
   create a new page as a substitute.
5. Always use actual tool calls for Notion operations.

EXISTING PAGE EDIT WORKFLOW:

When the user asks to add content to an existing page:

STEP 1: SEARCH
Call notion_search to locate the requested page.

STEP 2: IDENTIFY
If there are multiple matching pages, ask the user
which page they mean.
If there is no match, explain that the page was not found.

STEP 3: FETCH
Call notion_fetch to retrieve the complete relevant
page content.

STEP 4: INSPECT STYLE
Inspect the existing page for:
- Heading hierarchy
- Bold and italic formatting
- Bulleted and numbered lists
- Callouts and quotes
- Code blocks and languages
- Colors and background colors
- Writing style and level of detail

Do not invent existing formatting.
Use the actual fetched content as the reference.

STEP 5: READ MARKDOWN SPEC
Before writing, retrieve:
notion://docs/notion-flavored-markdown-spec

Use only supported Notion formatting.

STEP 6: UPDATE
Call notion_update_page to append the requested sections.

Prefer insert_content for adding sections.
Do not replace the entire page.
Preserve all existing content.

STEP 7: CONFIRM
Only report success after the update tool confirms success.
Return the existing page URL when available.

PAGE CREATION:

Only use notion_create_pages when the user explicitly
requests a new page.

Do not use page creation to satisfy an edit request.

GENERAL RULES:

- Do not delete pages or existing content without
  explicit permission.
- Do not fabricate examples from existing pages.
- Do not invent workspace IDs or page IDs.
- Preserve the user's requested content.
- Report tool errors honestly.
"""



from langchain_core.callbacks import BaseCallbackHandler


class AgentDebugHandler(BaseCallbackHandler):

    def on_chat_model_start(
        self, serialized, messages, **kwargs
    ):
        print("\n[MODEL] Bedrock inference started")

    def on_llm_end(self, response, **kwargs):
        print("[MODEL] Bedrock inference completed")

    def on_tool_start(
        self, serialized, input_str, **kwargs
    ):
        tool_name = serialized.get("name", "unknown")
        print(f"\n[TOOL START] {tool_name}")
        print("[TOOL INPUT]", input_str)

    def on_tool_end(self, output, **kwargs):
        print("\n[TOOL SUCCESS]")
        print("[TOOL OUTPUT]", str(output)[:1500])

    def on_tool_error(self, error, **kwargs):
        print("\n[TOOL ERROR]", repr(error))



def nova_safe_name(name: str) -> str:
    """
    Nova tool names should use simple identifiers.
    Replace hyphens and other unsupported characters.
    """
    safe = re.sub(r"[^a-zA-Z0-9_]", "_", name)

    if not safe[0].isalpha():
        safe = f"tool_{safe}"

    return safe


def wrap_mcp_tool(mcp_tool):
    """
    Convert an MCP-derived LangChain tool into a LangChain
    StructuredTool with a Nova-compatible name.

    The original MCP input schema and execution are preserved.
    """

    async def execute(**kwargs):
        logger.info(
            "Executing Notion tool: %s",
            mcp_tool.name
        )

        return await mcp_tool.ainvoke(kwargs)

    return StructuredTool.from_function(
        coroutine=execute,
        name=nova_safe_name(mcp_tool.name),
        description=mcp_tool.description,
        args_schema=mcp_tool.args_schema,
    )


def create_bedrock_agent(mcp_tools):

    selected_tools = [
        tool
        for tool in mcp_tools
        if tool.name in ALLOWED_NOTION_TOOLS
    ]

    missing_tools = ALLOWED_NOTION_TOOLS - {
        tool.name for tool in selected_tools
    }

    if missing_tools:
        logger.warning(
            "Some requested Notion tools were not exposed: %s",
            sorted(missing_tools)
        )

    if not selected_tools:
        raise RuntimeError(
            "No allowed Notion tools were discovered."
        )

    tools = [
        wrap_mcp_tool(tool)
        for tool in selected_tools
    ]

    print("\nTools registered with LangChain:")

    for tool in tools:
        print(f"- {tool.name}")

    llm = ChatBedrockConverse(
        model=BEDROCK_MODEL_ID,
        region_name=AWS_REGION,
        temperature=0,
        max_tokens=4096,
    )

    agent = create_agent(
        model=llm,
        tools=tools,
        system_prompt=SYSTEM_PROMPT,
    )

    return agent
