from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer


CHROMA_DIR = Path(__file__).parent.parent / "data" / "chroma"

model = SentenceTransformer("BAAI/bge-small-en-v1.5")

client = chromadb.PersistentClient(path=str(CHROMA_DIR))

collection = client.get_collection(name="plannly_docs") # search.py expects ingestion to have already happened.

def retrieve(question, n_results=3):
    question_embedding = model.encode([question])

    results = collection.query(                 # basically tells ChromaDB: Compare this vector against the vectors stored in plannly_docs and give me the n_results closest ones.
        query_embeddings=question_embedding.tolist(),
        n_results=n_results
    )

    retrieved_documents = []

    for i in range(n_results):
        retrieved_documents.append({
            "content": results["documents"][0][i],
            "title": results["metadatas"][0][i]["title"],
            "url": results["metadatas"][0][i]["url"],
            "category": results["metadatas"][0][i]["category"],
            "distance": results["distances"][0][i]
        })

    return retrieved_documents


CONFIDENCE_THRESHOLD = 0.30

def is_confident(results):
    if not results:
        return False

    best_distance = results[0]["distance"]

    return best_distance <= CONFIDENCE_THRESHOLD