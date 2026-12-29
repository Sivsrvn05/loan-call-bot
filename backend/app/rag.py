"""RAG: split policy documents, embed them, search them in ChromaDB."""
import os
from pathlib import Path
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter


def get_store() -> Chroma:
    return Chroma(collection_name="policies", persist_directory="chroma_db",
                  embedding_function=OllamaEmbeddings(
                      model=os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text"),
                      base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")))


def ingest(folder: str = "data/docs") -> int:
    splitter = RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=40)
    texts = []
    for path in Path(folder).glob("*.md"):
        texts += splitter.split_text(path.read_text(encoding="utf-8"))
    ids = [f"chunk-{i}" for i in range(len(texts))]  # stable ids: no duplicates
    get_store().add_texts(texts, ids=ids)
    return len(texts)


def search(question: str) -> str:
    return "\n\n".join(d.page_content for d in get_store().similarity_search(question, k=3))


if __name__ == "__main__":
    print(f"Indexed {ingest()} chunks")
