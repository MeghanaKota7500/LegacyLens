import os
import glob
import chromadb
from chromadb.utils import embedding_functions
from src.config import CHROMA_DIR, COLLECTION_NAME, EMBEDDING_MODEL, TOP_K


class KnowledgeBase:

    def __init__(self):
        # Local embeddings — no API calls, runs on your CPU, totally free
        self.embedder = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name=EMBEDDING_MODEL
        )
        # Persistent client — data survives between runs
        self.client = chromadb.PersistentClient(path=CHROMA_DIR)
        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME,
            embedding_function=self.embedder,
        )

    def ingest(self, knowledge_dir: str = "./knowledge_base") -> int:
        
        files = glob.glob(os.path.join(knowledge_dir, "*.md"))
        if not files:
            print(f"No .md files found in {knowledge_dir}")
            return 0

        docs, ids, metadatas = [], [], []
        for file_path in files:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
            chunks = [c.strip() for c in content.split("\n\n") if len(c.strip()) > 50]
            filename = os.path.basename(file_path)
            for i, chunk in enumerate(chunks):
                docs.append(chunk)
                ids.append(f"{filename}_{i}")
                metadatas.append({"source": filename})

        if docs:
            self.collection.upsert(documents=docs, ids=ids, metadatas=metadatas)
        return len(docs)

    def retrieve(self, query: str, k: int = TOP_K) -> list[dict]:
        
        results = self.collection.query(query_texts=[query], n_results=k)
        if not results["documents"] or not results["documents"][0]:
            return []
        return [
            {"text": doc, "source": meta["source"]}
            for doc, meta in zip(results["documents"][0], results["metadatas"][0])
        ]

    def format_context(self, chunks: list[dict]) -> str:
        if not chunks:
            return "(No relevant context found in knowledge base.)"
        parts = []
        for i, chunk in enumerate(chunks, 1):
            parts.append(f"[Source {i}: {chunk['source']}]\n{chunk['text']}")
        return "\n\n".join(parts)
