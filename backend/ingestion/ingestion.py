from backend.ingestion.loader import load_file
from backend.ingestion.preprocessing import clean_text
from backend.ingestion.chunker import chunk_documents
from backend.ingestion.embedder import embedding
from backend.ingestion.vector_db import insert_into_vdb
from backend.core.bm25 import initialize_bm25


def ingest_data(file):
    df=load_file(file)
    preprocessed_df=clean_text(df)
    chunks_df=chunk_documents(preprocessed_df)
    df_with_embeddings=embedding(chunks_df)
    insert_into_vdb(df_with_embeddings)
       

    initialize_bm25()
    