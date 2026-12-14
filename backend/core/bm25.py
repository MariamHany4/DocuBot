#Setting up BM25 which is our model for sparse search (keyword search)
import re
from rank_bm25 import BM25Okapi

from backend.ingestion.vector_db import collection


bm25_model = None
corpus_records = []


def tokenize(text):
    return re.findall(r"\b\w+\b", text.lower())


def initialize_bm25():
    global bm25_model, corpus_records

    data = collection.get(
        include=["documents", "metadatas"]
    )

    documents = data["documents"]
    ids = data["ids"]
    metadatas = data["metadatas"]

    print("ChromaDB documents:", len(ids))

    if not documents:
        print("WARNING: ChromaDB is empty. BM25 not initialized.")
        bm25_model = None
        corpus_records = []
        return bm25_model, corpus_records

    tokenized_documents = [
        tokenize(doc) for doc in documents
    ]

    bm25_model = BM25Okapi(tokenized_documents)

    corpus_records = [
        {
            "id": ids[i],
            "document": documents[i],
            "metadata": metadatas[i]
        }
        for i in range(len(ids))
    ]

    print(f"BM25 initialized with {len(documents)} documents")

    return bm25_model, corpus_records