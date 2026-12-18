import pandas as pd
import chromadb
from backend.core.config import CHROMA_DB_PATH


client = chromadb.PersistentClient(path=CHROMA_DB_PATH)

collection = client.get_or_create_collection(
    name="chatbot",
    metadata={"hnsw:space": "cosine"} 
    #HNSW Hierarchical Navigable Small World
    #its an Approximate Nearest Neighbor (ANN) algorithm used to 
    #efficiently find similar vectors in a vector database
    #cosine similarity measures the angle between two embedding vectors
)

def insert_into_vdb(df):

    # Prepare DataFrame for ChromaDB
    upload_df = pd.DataFrame({
        'id': df['chunk_id'].astype(str),
        'embeddings': df['embedding'].apply(
            lambda x: x.detach().cpu().numpy().astype(float).tolist()
        ),
        'documents': df['text'],
        'metadatas': df.apply(
            lambda row: {
                'source': str(row['source']),
                'page_label': str(row['page_label']),
                'page_id': str(row['page_id'])
            },
            axis=1
        )
    })

    collection.upsert(
        ids=upload_df['id'].tolist(),
        embeddings=upload_df['embeddings'].tolist(),
        documents=upload_df['documents'].tolist(),
        metadatas=upload_df['metadatas'].tolist()
    )

    print(f"Uploaded: {len(upload_df)} vectors")
    print("ChromaDB collection count:", collection.count())

