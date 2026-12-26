
from bedrock_agentcore.runtime import BedrockAgentCoreApp
from model.load import load_model
from model.agent import create_bedrock_agent

app = BedrockAgentCoreApp()

SYSTEM_PROMPT = "You are a helpful assistant. Use tools when appropriate."

agent = create_bedrock_agent()

# tools = [add_numbers]

# agent = create_agent(
#     model=load_model(),
#     tools=tools,
#     system_prompt=SYSTEM_PROMPT,
#     checkpointer=InMemorySaver(),
# )


@app.entrypoint
def invoke(payload, context):

    prompt = payload.get("prompt")

    if not prompt or not isinstance(prompt, str):
        raise ValueError("A valid prompt is required")

    # Invoke LangChain agent
    response = agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ]
    })

    # Extract final assistant response
    final_message = response["messages"][-1]

    return {
        "response": final_message.content
    }

if __name__ == "__main__":
    app.run()
