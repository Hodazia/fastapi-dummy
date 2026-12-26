import os

from langchain.chat_models import init_chat_model
from langchain_core.language_models import BaseChatModel


def load_model() -> BaseChatModel:
    """Get a Bedrock chat model using IAM credentials."""
    model_id = os.getenv("BEDROCK_MODEL_ID", "apac.amazon.nova-lite-v1:0")
    region = os.getenv("AWS_REGION") or "ap-south-1"
    return init_chat_model(
        model_id,
        model_provider="bedrock_converse",
        region_name=region,
    )
