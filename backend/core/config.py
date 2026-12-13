import os
from dotenv import load_dotenv
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')


#Initialize base directory and load .env
BASE_DIR=Path(__file__).resolve().parents[2]
ENV_PATH = BASE_DIR / ".env"

load_dotenv(ENV_PATH, override=True)

#load .env variables
AGENTIC_CHUNKING_MODEL_NAME=os.getenv("AGENTIC_CHUNKING_MODEL_NAME")
GEMINI_API_KEY=os.getenv("GEMINI_API_KEY")
EMBEDDER_MODEL_NAME=os.getenv("EMBEDDER_MODEL_NAME")

RESPONSE_MODEL_NAME=os.getenv("RESPONSE_MODEL_NAME")

RERANKER_MODEL_NAME=os.getenv("RERANKER_MODEL_NAME")
SPARSE_SEARCH_MODEL_NAME=os.getenv("SPARSE_SEARCH_MODEL_NAME")
GROQ_API_KEY=os.getenv("GROQ_API_KEY")
LLM_TEMP=os.getenv("LLM_TEMP")
DATABASE_URL=os.getenv("DATABASE_URL")
UPLOAD_DIR_PATH=os.getenv("UPLOAD_DIR_PATH")

#Create upload directory if it doesnt exist
UPLOAD_DIR = Path(UPLOAD_DIR_PATH)
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

#Prompt template files
GENERATION_PROMPT_FILE=os.path.join(BASE_DIR,'backend/prompt_templates/generation_prompt.txt')
CHUNKING_PROMPT_FILE=os.path.join(BASE_DIR,'backend/prompt_templates/chunking_prompt.txt')

#Chroma DB Path
CHROMA_DB_PATH = os.path.join(BASE_DIR, "chroma_db")

#Loading prompt templates
with open(GENERATION_PROMPT_FILE, "r", encoding="utf-8") as f:
    RAG_PROMPT = f.read()

with open(CHUNKING_PROMPT_FILE,'r',encoding='utf-8') as f:
    CHUNKING_PROMPT=f.read()