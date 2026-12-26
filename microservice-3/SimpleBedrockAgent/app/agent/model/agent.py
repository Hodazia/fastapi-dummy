
import os

from langchain.agents import create_agent
from langchain_aws import ChatBedrockConverse

from model.tools import calculator, get_current_time


MODEL_ID = os.getenv(
    "BEDROCK_MODEL_ID",
    "amazon.nova-lite-v1:0"
)

REGION = os.getenv(
    "AWS_REGION",
    "us-east-1"
)


def create_bedrock_agent():

    # Initialize Amazon Bedrock model
    llm = ChatBedrockConverse(
        model=MODEL_ID,
        region_name=REGION,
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
        """
    )

    return agent
