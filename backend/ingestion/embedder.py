
from backend.core.models import embedding_model

def embedding(df):
    text=df['text'].tolist()
    document_embeddings = embedding_model.encode(
        text,
        task="retrieval",
        prompt_name="document",
    )
    df['embedding']=list(document_embeddings)
    return df