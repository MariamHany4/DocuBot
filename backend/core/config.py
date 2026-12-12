import os
from dotenv import load_dotenv
from pathlib import Path
from pinecone import Pinecone
from pinecone import ServerlessSpec


#Initialize base directory and load .env
BASE_DIR=Path(__file__).resolve.parents[2]
load_dotenv(BASE_DIR / ".env")

#load .env variables
AGENTIC_CHUNKING_MODEL_NAME=os.getenv("AGENTIC_CHUNKING_MODEL_NAME")
EMBEDDER_MODEL_NAME=os.getenv("EMBEDDER_MODEL_NAME")
RESPONSE_MODEL_NAME=os.getenv("RESPONSE_MODEL_NAME")
PINECONE_API_KEY=os.getenv("PINECONE_API_KEY")
ANTHROPIC_API_KEY=os.getenv("ANTHROPIC_API_KEY")
PINECONE_INDEX_NAME=os.getenv("PINECONE_INDEX_NAME")
PINECONE_INDEX_HOST=os.getenv("PINECONE_INDEX_HOST")
LLM_TEMP=os.getenv("LLM_TEMP")


#initialize pinecone
pc = Pinecone(api_key=PINECONE_API_KEY)

if not pc.has_index(PINECONE_INDEX_NAME):

    pc.create_index(
        name=PINECONE_INDEX_NAME,
        dimension=768,
        metric="cosine",
        spec=ServerlessSpec(
            cloud="aws",
            region="us-east-1"
        )
    )
