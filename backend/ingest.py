from pathlib import Path

import chromadb
import frontmatter # seperate our all text to document
from sentence_transformers import SentenceTransformer


# ---------------------------------------------------------
# Configuration
# ---------------------------------------------------------

DOCS_DIR = Path(__file__).parent.parent / "data" / "docs"
CHROMA_DIR = Path(__file__).parent.parent / "data" / "chroma"

COLLECTION_NAME = "plannly_docs"
EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"


# ---------------------------------------------------------
# 1. Load Plannly documentation
# ---------------------------------------------------------

markdown_files = sorted(DOCS_DIR.glob("*.md")) # We sort the files so things run the same way every single time.

documents = []

for file_path in markdown_files:
    document = frontmatter.load(file_path) # frontmatter - seperate our all text to document["title"],
    #                                      # document["url"], document["category"], document.content

    documents.append({
        "title": document["title"],
        "url": document["url"],
        "category": document["category"],
        "content": document.content
    })

print("Documents loaded:", len(documents))


# ---------------------------------------------------------
# 2. Create chunks
# ---------------------------------------------------------

# Our Plannly articles are short enough to use one complete
# article as one chunk.

chunks = []

for document in documents:
    chunks.append({
        "title": document["title"],
        "url": document["url"],
        "category": document["category"],
        "section": "full_article",
        "content": document["content"]
    })

print("Chunks created:", len(chunks))


# ---------------------------------------------------------
# 3. Create embeddings
# ---------------------------------------------------------

model = SentenceTransformer(EMBEDDING_MODEL) # embending model` BAAI/bge-small-en-v1.5

chunk_texts = [chunk["content"] for chunk in chunks]

embeddings = model.encode(chunk_texts)

print("Embeddings created:", len(embeddings))
print("Embedding dimension:", embeddings.shape[1])


# ---------------------------------------------------------
# 4. Connect to ChromaDB
# ---------------------------------------------------------

client = chromadb.PersistentClient(path=str(CHROMA_DIR))    # client is connection/interface for working with ChromaDB.

collection = client.get_or_create_collection(       # collection is a container for storing and retrieving data in ChromaDB
    name=COLLECTION_NAME,
    configuration={
        "hnsw": {                       # HNSW is the search/indexing algorithm ChromaDB uses to find similar vectors efficiently.
            "space": "cosine"           # It tells ChromaDB how we want vectors compared.
        }
    }
)

print("Chroma collection:", collection.name)


# ---------------------------------------------------------
# 5. Store chunks in ChromaDB
# ---------------------------------------------------------

ids = [f"doc_{i}" for i in range(len(chunks))]

metadatas = [
    {
        "title": chunk["title"],
        "url": chunk["url"],
        "category": chunk["category"],
        "section": chunk["section"]
    }
    for chunk in chunks
]

collection.upsert(  # For each id: ID doesn't exist → INSERT / ID exists → UPDATE
    ids=ids,
    documents=chunk_texts,
    embeddings=embeddings.tolist(),
    metadatas=metadatas
)

print("Items stored in Chroma:", collection.count())