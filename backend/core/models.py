import os
import torch
from langchain_groq import ChatGroq
from transformers import AutoModel
from anthropic import Anthropic
from sentence_transformers import CrossEncoder
from fastembed import SparseTextEmbedding
from google import genai

from backend.core.config import AGENTIC_CHUNKING_MODEL_NAME
from backend.core.config import LLM_TEMP
from backend.core.config import EMBEDDER_MODEL_NAME
from backend.core.config import RERANKER_MODEL_NAME
from backend.core.config import SPARSE_SEARCH_MODEL_NAME
from backend.core.config import GEMINI_API_KEY
from backend.core.config import GROQ_API_KEY


llm = ChatGroq(
    model=AGENTIC_CHUNKING_MODEL_NAME,
    temperature=float(LLM_TEMP),
    api_key=GROQ_API_KEY
)


response_model = genai.Client(api_key=GEMINI_API_KEY)


embedding_model = AutoModel.from_pretrained(
    EMBEDDER_MODEL_NAME,
    trust_remote_code=True,
    attn_implementation="eager",
    dtype=torch.float32
)
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
embedding_model = embedding_model.to(device=device)

reranker_model = CrossEncoder(RERANKER_MODEL_NAME)

# Sparse retrieval model for hybrid search
bm25_model = SparseTextEmbedding(model_name=SPARSE_SEARCH_MODEL_NAME)



