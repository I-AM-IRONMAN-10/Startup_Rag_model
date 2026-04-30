import os
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document
from app.core.config import settings

def load_text_chunks(filepath: str):
    """Simple procedural parser for policy documents."""
    if not os.path.exists(filepath):
        return []

    with open(filepath, "r", encoding="utf-8") as f:
        text = f.read()

    # Split roughly by SECTION header
    blocks = text.split("================================================================================")
    
    chunks = []
    current_section = "General"
    
    for block in blocks:
        block = block.strip()
        if not block:
            continue
            
        if block.startswith("SECTION"):
            current_section = block.split("\n")[0]
            
        # Determine access level
        level = 1
        low = current_section.lower()
        if "executive" in low or "board" in low: level = 5
        elif "legal" in low or "compliance" in low: level = 4
        elif "hr" in low or "finance" in low: level = 3
        elif "manager" in low: level = 2

        # Basic hard split every 800 chars for simplicity
        chunk_size = 800
        for i in range(0, len(block), chunk_size):
            chunk_text = block[i:i+chunk_size]
            chunks.append(Document(
                page_content=chunk_text,
                metadata={
                    "source": "Rules_and_Regs",
                    "section": current_section,
                    "access_level": level,
                    "version": "1.0"
                }
            ))
            
    return chunks

def ingest_file(filepath: str):
    """Directly ingest into Chroma."""
    docs = load_text_chunks(filepath)
    if not docs:
        return 0

    embeddings = HuggingFaceEmbeddings(model_name="BAAI/bge-small-en-v1.5")
    db = Chroma(
        persist_directory=settings.CHROMA_PERSIST_DIRECTORY,
        embedding_function=embeddings,
        collection_name="san_aci_policies"
    )
    db.add_documents(docs)
    return len(docs)
