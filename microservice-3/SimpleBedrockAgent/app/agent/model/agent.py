
import os

from langchain.agents import create_agent
from langchain_aws import ChatBedrockConverse

from model.tools import calculator, get_current_time


def create_bedrock_agent(checkpointer=None):
    # Read at call time so runtime-injected env vars always win.
    # In ap-south-1 (Mumbai), Nova models require a cross-region inference
    # profile such as apac.amazon.nova-lite-v1:0 instead of the raw model ID.
    model_id = os.getenv("BEDROCK_MODEL_ID", "apac.amazon.nova-lite-v1:0")
    region = os.getenv("AWS_REGION") or "ap-south-1"

    # Initialize Amazon Bedrock model
    llm = ChatBedrockConverse(
        model=model_id,
        region_name=region,
        temperature=0.2,
        max_tokens=1024
    )

    # Register tools
    tools = [
        calculator,
        get_current_time
    ]

    # Create LangChain agent
    agent = create_agent(
        model=llm,
        tools=tools,
        system_prompt="""
        You are a helpful AI assistant.

        You can:
        1. Perform mathematical calculations.
        2. Get the current UTC date and time.
        3. Answer general questions.

        Instructions:
        - Use calculator for arithmetic calculations.
        - Use get_current_time when the user asks about current time.
        - Do not invent tool outputs.
        - Explain your answers clearly.
        """,
        checkpointer=checkpointer,
    )

    return agent
