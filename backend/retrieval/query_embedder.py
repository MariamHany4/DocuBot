from core.models import embedding_model

def query_embedding(query):
    # Encode query
    query_embeddings = embedding_model.encode(
        texts=query,
        task="retrieval",
        prompt_name="query",
    )

    return query_embeddings