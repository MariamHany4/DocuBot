from backend.core.models import embedding_model

def query_embedding(query):

    query_embeddings = embedding_model.encode(
        texts=[query],  # Wrap query in a list
        task="retrieval",
        prompt_name="query",
    )

    return query_embeddings[0].detach().cpu().numpy().tolist()