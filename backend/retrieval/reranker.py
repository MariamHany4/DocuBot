from backend.core.models import reranker_model
import pandas as pd



def reranking(query,chunks):
    if chunks.empty:
        return pd.DataFrame(
            columns=["id", "document", "metadata", "rank"]
        )

    scores = reranker_model.predict([(query, chunk) for chunk in chunks["document"]])
    
    return pd.DataFrame({
            "id": chunks["id"],
            "document": chunks["document"],
            "metadata": chunks["metadata"],
            "rank": scores
        }).sort_values(by="rank",ascending=False).reset_index(drop=True)