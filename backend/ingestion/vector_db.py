import pandas as pd
import os 
from core.config import PINECONE_API_KEY
from core.config import PINECONE_INDEX_NAME
from core.config import PINECONE_INDEX_HOST

from pinecone.grpc import PineconeGRPC as Pinecone


from core.config import pc


def insert_into_vdb(df):

    index = pc.Index(host=PINECONE_INDEX_HOST)

    # Prepare DataFrame for Pinecone
    upload_df = pd.DataFrame({
        'id': df['chunk_id'].astype(str),
        'values': df['embedding'].apply(list),
        'metadata': df.apply(
            lambda row: {
                'text': row['text'],
                'source': row['source'],
                'page_label': row['page_label'],
                'page_id': row['page_id']
            },
            axis=1
        )
    })

    # Upload
    response = index.upsert_from_dataframe(
        upload_df,
        namespace="chatbot",
        batch_size=500
    )

    print(f"Uploaded: {response.upserted_count} vectors")
