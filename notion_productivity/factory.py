from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langchain_aws import ChatBedrockConverse
from langgraph.checkpoint.memory import InMemorySaver

from config import (
    AWS_REGION,
    BEDROCK_MODEL_ID
)

from prompts import SYSTEM_PROMPT


def create_bedrock_model():

    return ChatBedrockConverse(
        model=BEDROCK_MODEL_ID,
        region_name=AWS_REGION,
        temperature=0,
        max_tokens=4096,
    )

def create_productivity_agent(tools):
    model = create_bedrock_model()

    checkpointer = InMemorySaver()

    approval_middleware = HumanInTheLoopMiddleware(
        interrupt_on={
            "gmail_send_message":{
                "allowed_decisions": [
                    "approve",
                    "reject",
                ]
            },

            "calendar_create_event": {
                "allowed_decisions": [
                    "approve",
                    "reject",
                ]
            },

            "calendar_update_event": {
                "allowed_decisions": [
                    "approve",
                    "reject",
                ]
            },
        }
    )

    agent = create_agent(
        model=model,
        tools=tools,
        system_prompt = SYSTEM_PROMPT,
        middleware=[
            approval_middleware,
        ],
    )

    return agent