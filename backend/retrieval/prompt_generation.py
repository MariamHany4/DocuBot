def generate_prompt(query,ranked_relevant_chunks):
    final_prompt = f"""
    You are a helpful AI assistant that answers questions using the provided retrieved context.

    Instructions:
    1. Answer the user's question using ONLY the information available in the retrieved context.
    2. Never make up information or use external knowledge.
    3. If the context does not contain enough information to answer, clearly state:
    "I don't have enough information in the provided context to answer this question."
    4. If the question is ambiguous or requires additional information, ask a relevant follow-up question.
    5. Provide clear, accurate, and well-structured answers.
    6. Display the source documents used to generate the answer, including their metadata or source identifiers when available.
    7. Only cite sources that actually support your answer.
    8. If multiple sources are relevant, use all of them.

    User Query:
    {query}

    Retrieved Context:
    {ranked_relevant_chunks}

    Answer:
    """

    return final_prompt