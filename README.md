# DocuBot – PDF-Based RAG Chatbot

DocuBot is a Retrieval-Augmented Generation (RAG) chatbot that allows users to upload PDF documents and interact with their content through natural language questions.

It processes uploaded documents, extracts and preprocesses their content, creates semantically meaningful chunks, and stores their embeddings in ChromaDB. When a user asks a question, DocuBot retrieves relevant information using hybrid search, reranks the retrieved chunks, and generates a context-aware response using Google's Gemini model.

## Features

- **PDF Upload:** Upload PDF documents for processing and indexing.
- **Text Preprocessing:** Clean extracted text by normalizing Unicode, removing unnecessary characters, fixing broken words, and handling repeated headers and footers.
- **Hybrid Chunking:** Combine recursive text splitting with LLM-based agentic chunking to preserve semantic relationships between paragraphs.
- **Vector Storage:** Store document embeddings and metadata in ChromaDB.
- **Hybrid Retrieval:** Retrieve relevant document chunks using dense vector search and sparse BM25 search.
- **Reranking:** Improve retrieval relevance using a cross-encoder reranking model.
- **Context-Aware Responses:** Generate answers using retrieved document chunks, conversation history, and the user's question.
- **Conversation History:** Maintain chat context across messages using SQLite.

## Tech Stack

| Component | Technology |
|---|---|
| Backend | FastAPI |
| Frontend | HTML, CSS, JavaScript |
| Vector Database | ChromaDB |
| Relational Database | SQLite |
| PDF Loading | LangChain PyPDFLoader |
| Text Processing | Python, Pandas, Regex |
| Chunking | Recursive Character Text Splitter + Agentic Chunking |
| Embedding Model | `jinaai/jina-embeddings-v5-text-nano` |
| Sparse Retrieval | BM25 |
| Reranker | `cross-encoder/ms-marco-MiniLM-L6-v2` |
| Response LLM | `gemini-3.5-flash-lite` |

## System Architecture

DocuBot consists of two main pipelines:

1. **Indexing (Ingestion) Pipeline:** Processes uploaded PDF documents and stores their embeddings in the vector database.
2. **Retrieval Pipeline:** Retrieves relevant document information and generates context-aware responses.

The application also uses two databases with separate responsibilities:

- **ChromaDB (Vector Database):** Stores document chunks, their embeddings, unique IDs, and associated metadata.
- **SQLite (Relational Database):** Stores conversation messages and chat context, organized by session ID.

## 1. Indexing / Ingestion Pipeline

The indexing pipeline transforms uploaded PDF documents into searchable vector representations.

### Step 1: PDF Loading

- Load uploaded PDF files using LangChain's `PyPDFLoader`.
- Extract document text page by page.
- Preserve page-related metadata, including source, page label, and page ID.

### Step 2: Text Preprocessing

Clean the extracted text before chunking to improve document quality.

The preprocessing stage includes:

- Unicode normalization using NFKC.
- Removal of irrelevant control characters.
- Removal of standalone page labels and page numbers.
- Reconstruction of words split across lines.
- Normalization of spaces and tabs.
- Removal of excessive newlines while preserving paragraph structure.
- Detection and removal of repeated headers and footers across PDF pages.

### Step 3: Document Chunking

DocuBot uses a hybrid chunking strategy combining recursive splitting and agentic chunking.

**A. Recursive Chunking**

Uses LangChain's `RecursiveCharacterTextSplitter` with:

- Chunk size: `3000` characters.
- Chunk overlap: `200` characters.
- Separators: paragraphs, newlines, sentences, spaces, and individual characters.

This creates smaller sections while maintaining some contextual overlap.

**B. Agentic Chunking**

An LLM-based approach is then applied to the recursively generated sections.

- Extract paragraphs from each section.
- Assign each paragraph a unique index.
- Send the numbered paragraphs to an LLM using a predefined chunking prompt.
- The LLM groups paragraphs according to their semantic relationships.
- Reconstruct chunks using the original paragraphs without rewriting or modifying their content.
- Validate the output to ensure every paragraph appears exactly once.

If the LLM returns invalid JSON or an invalid grouping, the original section is preserved as a fallback.

### Step 4: Embedding Generation

Generate vector embeddings for the final document chunks using:

`jinaai/jina-embeddings-v5-text-nano`

Each chunk is transformed into a numerical vector representation.

### Step 5: Vector Database Storage

Store the generated embeddings in ChromaDB along with their corresponding text and metadata.

Each stored record contains:

- `id`: Unique chunk identifier.
- `embedding`: Generated embedding vector.
- `document`: Original chunk text.
- `metadata`:
  - `source`
  - `page_label`
  - `page_id`

This makes the document chunks searchable during the retrieval stage.

## 2. Retrieval Pipeline

The retrieval pipeline processes user questions, finds relevant document chunks, and generates answers using the retrieved context.

### Step 1: Query Embedding

The user's question is converted into an embedding using the same embedding model used during indexing:

`jinaai/jina-embeddings-v5-text-nano`

Using the same embedding model ensures consistency between document and query vector representations.

### Step 2: Hybrid Search

DocuBot uses hybrid retrieval to combine two complementary search approaches:

**A. Dense Retrieval**

- Uses semantic vector search through ChromaDB.
- Retrieves chunks based on embedding similarity.
- Helps identify relevant content even when the user's wording differs from the document.

**B. Sparse Retrieval**

- Uses BM25 keyword-based retrieval.
- Finds relevant chunks based on keyword matches and term importance.
- Helps retrieve specific terms, names, technical expressions, and keywords.

Combining dense and sparse retrieval improves the chances of finding relevant information.

### Step 3: Reranking

The retrieved candidates are passed to a cross-encoder reranking model:

`cross-encoder/ms-marco-MiniLM-L6-v2`

The reranker evaluates the relevance between the user's query and each retrieved chunk, allowing the system to prioritize the most relevant results before generating the answer.

### Step 4: Prompt Construction

The final prompt combines:

- System instructions.
- Retrieved document chunks.
- Conversation history.
- Current user query.

This provides the language model with the relevant document information and previous conversation context.

### Step 5: Response Generation

The constructed prompt is sent to:

`gemini-3.5-flash-lite`

Gemini generates the final response based on the provided context and retrieved document information.

## 3. Conversation Management

DocuBot uses SQLite to maintain conversation history independently of the vector database.

### Database Model

The `ChatMessage` model stores messages using the following fields:

| Field | Description |
|---|---|
| `id` | Primary key |
| `session_id` | Identifies the conversation session |
| `role` | Message role, such as user or assistant |
| `content` | Message content |

### Chat History Management

The `chat_history.py` module provides two main functions:

- `get_history()`: Retrieves previous messages associated with a session ID.
- `save_chat_message()`: Saves new user and assistant messages to the database.

The session ID allows the application to associate messages with the correct conversation and provide conversation history during response generation.

## 4. Backend API

The backend is implemented using FastAPI and exposes two main endpoints.

| Method | Endpoint | Description |
|---|---|---|
| POST | `/uploadfile/` | Accepts PDF uploads and triggers the ingestion pipeline. |
| POST | `/chat/` | Accepts user messages and returns AI-generated responses. |

### Request Schema

`UserRequest`

- `session_id`: Identifies the current conversation.
- `message`: User's question or message.

### Response Schema

`AIResponse`

- `session_id`: Identifies the conversation.
- `response`: Generated chatbot response.

## 5. Frontend

The frontend is built using standard web technologies:

- **HTML (`index.html`):** Defines the chatbot interface.
- **CSS (`style.css`):** Handles the application's layout and visual styling.
- **JavaScript (`script.js`):** Manages frontend interactions, communication with the FastAPI backend, session handling, and message rendering.

## Installation and Setup

### 1. Clone the Repository

```bash
git clone "https://github.com/MariamHany4/DocuBot"
cd DocuBot
```

### 2. Create a Virtual Environment

```bash
python -m venv chatbot_venv
```

Activate it on Windows:

```bash
chatbot_venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file and configure the required API credentials and model settings.


### 5. Start the Backend

```bash
uvicorn backend.app.main:app --reload
```

The FastAPI backend will be available at:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

### 6. Run the Frontend

Open `frontend/index.html` using a local development server or configure your preferred frontend server.

## How It Works


             PDF Upload
                  |
                  v
          PDF Text Extraction
                  |
                  v
          Text Preprocessing
                  |
                  v
           Recursive Chunking
                  |
                  v
            Agentic Chunking
                  |
                  v
           Embedding Generation
                  |
                  v
               ChromaDB
                  |
                  |
            User Query
                    |
                    v
            Query Embedding
                    |
                    v
                Hybrid Search
            /             \
        Dense Search     BM25 Search
            \             /
                    |
                    v
                Reranking
                    |
                    v
            Prompt Construction
                    |
            +-----+------+
            |            |
        Retrieved     Chat History
        Chunks       (SQLite)
            |            |
            +-----+------+
                    |
                    v
            Gemini LLM
                    |
                    v
            Generated Answer
'''