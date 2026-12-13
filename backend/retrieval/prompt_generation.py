from backend.core.config import RAG_PROMPT
from langchain_core.prompts import PromptTemplate


def generate_prompt(query,ranked_relevant_chunks,chat_history):
    prompt = PromptTemplate(template=RAG_PROMPT,input_variables=['chat_history','query','ranked_relevant_chunks'])
    return prompt.format(chat_history=chat_history,query=query,ranked_relevant_chunks=ranked_relevant_chunks)