
import pandas as pd

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


def recursive_split(documents):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        separators=[
            "\n\n",
            "\n",
            ". ",
            " ",
            ""
        ],
        length_function=len,
        keep_separator=True
    )

    return splitter.split_documents(documents)


def chunk_documents(df):

    # Convert DataFrame rows into LangChain Documents
    documents = [
        Document(
            page_content=str(row['text']),
            metadata={
                'source': row['source'],
                'page_label': row['page_label'],
                'page_id': row['page_id']
            }
        )
        for _, row in df.iterrows()
        if pd.notna(row['text']) and str(row['text']).strip()
    ]

    # Recursive chunking with overlap
    final_chunks = recursive_split(documents)

    # Convert chunks into DataFrame
    chunks_df = pd.DataFrame([
        {
            'chunk_id': i,
            'text': chunk.page_content,
            **chunk.metadata
        }
        for i, chunk in enumerate(final_chunks)
    ])
    print(chunks_df)

    pd.set_option('display.max_colwidth', None)
    pd.set_option('display.max_rows', None)
    pd.set_option('display.max_columns', None)

    for i in range(len(chunks_df)):
        print(f"\n{'='*50}")
        print(f"CHUNK {i}")
        print(f"{'='*50}")
        print(chunks_df.iloc[i]['text'])

    return chunks_df