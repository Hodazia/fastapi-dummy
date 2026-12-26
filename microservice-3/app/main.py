
from bedrock_agentcore.runtime import BedrockAgentCoreApp

from agent import create_bedrock_agent


# Initialize AgentCore application
app = BedrockAgentCoreApp()

# Initialize agent once when the runtime starts
agent = create_bedrock_agent()


# @app.entrypoint
# def invoke(payload, context):

#     prompt = payload.get("prompt")

#     if not prompt or not isinstance(prompt, str):
#         raise ValueError("A valid prompt is required")

#     # Invoke LangChain agent
#     response = agent.invoke({
#         "messages": [
#             {
#                 "role": "user",
#                 "content": prompt
#             }
#         ]
#     })

#     # Extract final assistant response
#     final_message = response["messages"][-1]

#     return {
#         "response": final_message.content
#     }

def simple_test():
    response = agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": "Tell me about India?"
            }
        ]
    })

    final_message = response["messages"][-1]

    print("response", final_message.content[1]["text"])

if __name__ == "__main__":
    simple_test()
