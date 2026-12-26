from bedrock_agentcore.runtime import BedrockAgentCoreApp
from langgraph.checkpoint.memory import InMemorySaver

from model.agent import create_bedrock_agent

app = BedrockAgentCoreApp()

# In-memory checkpointer; AgentCore sends the same session_id on every turn
# of a runtime session, so we use it as the LangGraph thread id.
checkpointer = InMemorySaver()
agent = create_bedrock_agent(checkpointer=checkpointer)


@app.entrypoint
def invoke(payload, context):
    prompt = payload.get("prompt")

    if not prompt or not isinstance(prompt, str):
        raise ValueError("A valid prompt is required")

    config = {}
    if context and getattr(context, "session_id", None):
        config = {"configurable": {"thread_id": context.session_id}}

    response = agent.invoke(
        {"messages": [{"role": "user", "content": prompt}]},
        config=config,
    )

    final_message = response["messages"][-1]
    return {"response": _text_content(final_message.content)}


def _text_content(content):
    """Return only text blocks; Nova can include reasoning_content blocks."""
    if isinstance(content, str):
        return content
    parts = []
    for block in content:
        if isinstance(block, dict) and block.get("type") == "text":
            parts.append(block.get("text", ""))
        elif getattr(block, "type", None) == "text":
            parts.append(getattr(block, "text", ""))
    return "".join(parts) if parts else str(content)


if __name__ == "__main__":
    app.run()
