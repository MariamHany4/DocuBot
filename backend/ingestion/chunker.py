import json
import re
import pandas as pd
from collections import defaultdict
import os 

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from langchain_core.documents import Document

from core.models import llm


def recursive_split(sections):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=3000,
        chunk_overlap=200,
        separators=[
            "\n\n",
            "\n",
            ". ",
            " ",
            ""
        ]
    )

    return splitter.split_documents(sections)



def agentic_chunk(section):

    text = section.page_content

    # Split text into paragraphs.
    paragraphs = [
        p.strip()
        for p in text.split("\n\n")
        if p.strip()
    ]

    if len(paragraphs) <= 1:
        return [section]

    numbered_paragraphs = "\n\n".join(
        f"[{i}] {paragraph}"
        for i, paragraph in enumerate(paragraphs)
    )

    prompt = f"""
    You are an expert document chunking agent.

    Your task is to group paragraphs into semantically coherent chunks.

    Rules:
    1. Group paragraphs that discuss the same topic.
    2. Keep related explanations, examples, and definitions together.
    3. Do not rewrite, summarize, or modify the paragraphs.
    4. Do not omit any paragraph.
    5. Do not duplicate paragraphs.
    6. Preserve the original paragraph order.
    7. Return only valid JSON.

    Return this format:
    {{
        "groups": [
            [0, 1],
            [2],
            [3, 4]
        ]
    }}

    Each number represents a paragraph ID.

    PARAGRAPHS:
    {numbered_paragraphs}
    """

    response = llm.invoke(prompt)

    try:

        result = json.loads(response.content)
        groups = result["groups"]

        # Validate that every paragraph appears exactly once.
        flattened = [
            paragraph_id
            for group in groups
            for paragraph_id in group
        ]

        if (
            sorted(flattened) != list(range(len(paragraphs)))
            or len(flattened) != len(set(flattened))
            or not all(isinstance(g, list) and g for g in groups)
        ):
            raise ValueError("Invalid paragraph grouping")

        chunks = []

        for group in groups:

            chunk_text = "\n\n".join(
                paragraphs[i] for i in group
            )

            chunks.append(
                Document(
                    page_content=chunk_text,
                    metadata=section.metadata.copy()
                )
            )

        return chunks

    except (json.JSONDecodeError, KeyError, TypeError, ValueError):
        # Fallback: preserve the original section.
        return [section]


def chunk_documents(df):
    # extract text from df
    documents = [
        Document(
            page_content=row['text'],
            metadata={
                'source': row['source'],
                'page_label': row['page_label'],
                'page_id' : row['page_id']
            }
        )
        for _, row in df.iterrows()
    ]
    
    # Recursive
    smaller_sections = recursive_split(documents)

    # Agentic
    final_chunks = []

    for section in smaller_sections:

        chunks = agentic_chunk(section)

        final_chunks.extend(chunks)

    # Convert final chunks into DataFrame
    chunks_df = pd.DataFrame([
        {
            'chunk_id': i,
            'text': chunk.page_content,
            **chunk.metadata
        }
        for i, chunk in enumerate(final_chunks)
    ])

    return chunks_df
