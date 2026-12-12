"""
Receive Query > Query Processing > Query Embedding > 
Similarity Search > Reranking > Prompt Generation > LLM
"""

from query_processor import preprocess_query
from query_embedder import query_embedding
from searcher import hybrid_search
from core.config import pc
from reranker import reranking
from prompt_generation import generate_prompt
from llm_response import generate_response

def retrieve(query):
    ## query=preprocess_query(query)
    query_embedding=query_embedding(query)
    relevant_chunks=hybrid_search(query,pc)
    ranked_relevant_chunks=reranking(relevant_chunks)
    final_prompt=generate_prompt(query,ranked_relevant_chunks)
    response=generate_response(final_prompt)
    return response
