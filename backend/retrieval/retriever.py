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


def retrieve(query, chat_history):

    print("\n" + "=" * 60)
    print("RETRIEVAL PIPELINE STARTED")
    print("=" * 60)

    # 1. Receive Query
    print("\n[1] RECEIVED QUERY:")
    print(query)

    # 2. Query Processing
    # query = preprocess_query(query)
    print("\n[2] QUERY AFTER PROCESSING:")
    print(query)

    # 3. Query Embedding
    print("\n[3] GENERATING QUERY EMBEDDING...")

    query_vector = query_embedding(query)

    print("Embedding generated successfully.")
    print("Embedding shape:", getattr(query_vector, "shape", "Unknown"))
    print("Embedding type:", type(query_vector))

    # 4. Hybrid Similarity Search
    print("\n[4] PERFORMING HYBRID SEARCH...")

    relevant_chunks = hybrid_search(
        query=query,
        query_embedding=query_vector,
        top_k=10
    )

    print("Hybrid search completed.")
    print("Retrieved chunks:", len(relevant_chunks))
    print("Result shape:", relevant_chunks.shape)

    if relevant_chunks.empty:
        print("WARNING: No relevant documents found.")
        print("=" * 60)
        return "No relevant documents found. Please upload a document first."

    print("\nRetrieved chunks preview:")
    print(relevant_chunks.head())

    # 5. Reranking
    print("\n[5] RERANKING RETRIEVED CHUNKS...")

    ranked_relevant_chunks = reranking(query, relevant_chunks)

    print("Reranking completed.")
    print("Reranked chunks:", len(ranked_relevant_chunks))

    print("\nReranked chunks preview:")
    print(ranked_relevant_chunks.head())

    # 6. Prompt Generation
    print("\n[6] GENERATING PROMPT...")

    final_prompt = generate_prompt(
        query,
        ranked_relevant_chunks,
        chat_history
    )

    print("Prompt generated successfully.")
    print("Prompt length:", len(final_prompt))
    print("\nPrompt preview:")
    print(final_prompt[:2000])

    # 7. LLM Response
    print("\n[7] GENERATING LLM RESPONSE...")

    response = generate_response(final_prompt)

    print("\nLLM RESPONSE:")
    print(response)

    print("\n" + "=" * 60)
    print("RETRIEVAL PIPELINE COMPLETED")
    print("=" * 60)

    return response