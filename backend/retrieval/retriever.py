"""
Receive Query > Query Processing > Query Embedding > 
Similarity Search > Reranking > Prompt Generation > LLM
"""


from backend.retrieval.query_processor import preprocess_query
from backend.retrieval.query_embedder import query_embedding
from backend.retrieval.searcher import hybrid_search

from backend.retrieval.reranker import reranking
from backend.retrieval.prompt_generation import generate_prompt
from backend.retrieval.llm_response import generate_response
from backend.app.memory.chat_history import get_history


def retrieve(query,chat_history):
    ## query=preprocess_query(query)
    query_vector = query_embedding(query)
    relevant_chunks=hybrid_search(query=query,query_embedding=query_vector,top_k=10)
    if relevant_chunks.empty:
        return "No relevant documents found. Please upload a document first."
    ranked_relevant_chunks=reranking(query,relevant_chunks)
    final_prompt=generate_prompt(query,ranked_relevant_chunks,chat_history)
    response=generate_response(final_prompt)
    return response
