import os
import torch
from langchain_groq import ChatGroq
from transformers import AutoModel
from anthropic import Anthropic

from core.config import AGENTIC_CHUNKING_MODEL_NAME
from core.config import LLM_TEMP
from core.config import EMBEDDER_MODEL_NAME
from core.config import RESPONSE_MODEL_NAME
from core.config import ANTHROPIC_API_KEY


llm = ChatGroq(
    model=AGENTIC_CHUNKING_MODEL_NAME,
    temperature=LLM_TEMP
)


response_model = Anthropic(
    api_key=ANTHROPIC_API_KEY
)


embedding_model = AutoModel.from_pretrained(
    EMBEDDER_MODEL_NAME,
    trust_remote_code=True,
    _attn_implementation="flash_attention_2",  # Recommended but optional
    dtype=torch.bfloat16,  # Recommended for GPUs
)
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
embedding_model = embedding_model.to(device=device)







