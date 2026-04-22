from pathlib import Path

import chromadb
from llama_index.core import (
    VectorStoreIndex,
    SimpleDirectoryReader,
    StorageContext,
    Settings,
)
from llama_index.vector_stores.chroma import ChromaVectorStore

from llama_index.llms.ollama import Ollama
from llama_index.embeddings.huggingface import HuggingFaceEmbedding


BASE_DIR = Path(__file__).resolve().parents[2]            # hr_chatbot/
PDF_DIR = BASE_DIR / "backend" / "data" / "pdfs"
CHROMA_DIR = BASE_DIR / "backend" / "storage"
COLLECTION_NAME = "hr_handbook_local"


def build_or_load_index() -> VectorStoreIndex:
    # Ensure folders exist
    PDF_DIR.mkdir(parents=True, exist_ok=True)
    CHROMA_DIR.mkdir(parents=True, exist_ok=True)

    # Local embeddings (free)
    Settings.embed_model = HuggingFaceEmbedding(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    # Local LLM via Ollama (free)
    Settings.llm = Ollama(model="llama3.2:1b", request_timeout=120.0)

    # Local persistent vector DB
    chroma_client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    chroma_collection = chroma_client.get_or_create_collection(COLLECTION_NAME)

    vector_store = ChromaVectorStore(chroma_collection=chroma_collection)
    storage_context = StorageContext.from_defaults(vector_store=vector_store)

    # If already indexed, reuse it
    if chroma_collection.count() > 0:
        return VectorStoreIndex.from_vector_store(
            vector_store=vector_store,
            storage_context=storage_context
        )

    # Otherwise: read PDFs and build index
    documents = SimpleDirectoryReader(str(PDF_DIR)).load_data()
    if not documents:
        raise RuntimeError(f"No documents found in: {PDF_DIR}. Add your PDF(s) there first.")

    return VectorStoreIndex.from_documents(documents, storage_context=storage_context)