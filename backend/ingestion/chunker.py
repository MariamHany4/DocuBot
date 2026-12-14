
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














# import json
# import re
# import pandas as pd
# from collections import defaultdict
# import os 

# from langchain_core.documents import Document
# from langchain_text_splitters import RecursiveCharacterTextSplitter

# from langchain_core.documents import Document
# from langchain_core.prompts import PromptTemplate

# from backend.core.models import llm
# from backend.core.config import CHUNKING_PROMPT

# def recursive_split(sections):

#     splitter = RecursiveCharacterTextSplitter(
#         chunk_size=3000,
#         chunk_overlap=200,
#         separators=[
#             "\n\n",
#             "\n",
#             ". ",
#             " ",
#             ""
#         ]
#     )

#     return splitter.split_documents(sections)



# def agentic_chunk(section):

#     text = section.page_content

#     # Split text into paragraphs.
#     paragraphs = [
#         p.strip()
#         for p in text.split("\n\n")
#         if p.strip()
#     ]

#     if len(paragraphs) <= 1:
#         return [section]

#     numbered_paragraphs = "\n\n".join(
#         f"[{i}] {paragraph}"
#         for i, paragraph in enumerate(paragraphs)
#     )


#     prompt=PromptTemplate(template=CHUNKING_PROMPT,input_variables=["numbered_paragraphs"])
#     prompt=prompt.format(numbered_paragraphs=numbered_paragraphs)
    
#     response = llm.invoke(prompt)

#     try:

#         result = json.loads(response.content)
#         groups = result["groups"]

#         # Validate that every paragraph appears exactly once.
#         flattened = [
#             paragraph_id
#             for group in groups
#             for paragraph_id in group
#         ]

#         if (
#             sorted(flattened) != list(range(len(paragraphs)))
#             or len(flattened) != len(set(flattened))
#             or not all(isinstance(g, list) and g for g in groups)
#         ):
#             raise ValueError("Invalid paragraph grouping")

#         chunks = []

#         for group in groups:

#             chunk_text = "\n\n".join(
#                 paragraphs[i] for i in group
#             )

#             chunks.append(
#                 Document(
#                     page_content=chunk_text,
#                     metadata=section.metadata.copy()
#                 )
#             )

#         return chunks

#     except (json.JSONDecodeError, KeyError, TypeError, ValueError):
#         # Fallback: preserve the original section.
#         return [section]


# def chunk_documents(df):
#     # extract text from df
#     documents = [
#         Document(
#             page_content=row['text'],
#             metadata={
#                 'source': row['source'],
#                 'page_label': row['page_label'],
#                 'page_id' : row['page_id']
#             }
#         )
#         for _, row in df.iterrows()
#     ]
    
#     # Recursive
#     smaller_sections = recursive_split(documents)

#     # Agentic
#     final_chunks = []

#     for section in smaller_sections:

#         chunks = agentic_chunk(section)

#         final_chunks.extend(chunks)

#     # Convert final chunks into DataFrame
#     chunks_df = pd.DataFrame([
#         {
#             'chunk_id': i,
#             'text': chunk.page_content,
#             **chunk.metadata
#         }
#         for i, chunk in enumerate(final_chunks)
#     ])
#     return chunks_df
