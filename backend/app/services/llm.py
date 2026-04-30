import os
from pydantic import BaseModel
from sqlalchemy.orm import Session
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from app.core.config import settings
from app.models.user import SystemConfig

def get_config_val(db: Session, key: str, default: str = "") -> str:
    """Helper to get config from DB"""
    rec = db.query(SystemConfig).filter(SystemConfig.key == key).first()
    return rec.value if rec else default

def query_policy(question: str, user_level: int, db: Session):
    """Direct, procedural RAG logic."""
    # 1. Init local embeddings & DB
    embeddings = HuggingFaceEmbeddings(model_name="BAAI/bge-small-en-v1.5")
    vector_db = Chroma(
        persist_directory=settings.CHROMA_PERSIST_DIRECTORY,
        embedding_function=embeddings,
        collection_name="san_aci_policies"
    )
    
    # 2. Retrieve docs (filtered by RBAC)
    retriever = vector_db.as_retriever(
        search_kwargs={"k": 4, "filter": {"access_level": {"$lte": user_level}}}
    )
    docs = retriever.invoke(question)
    
    # 3. Format Context
    context_text = "\n\n".join([f"[Source: {d.metadata.get('section', 'Unknown')}]\n{d.page_content}" for d in docs])
    
    # 4. Get dynamic Groq config
    groq_api_key = get_config_val(db, "GROQ_API_KEY")
    groq_model = get_config_val(db, "GROQ_MODEL", "llama3-70b-8192")
    
    if not groq_api_key:
        return {"answer": "Error: GROQ_API_KEY not configured by CEO/Admin.", "sources": [d.metadata for d in docs]}
        
    # 5. Execute LLM Query
    llm = ChatGroq(
        api_key=groq_api_key, 
        model_name=groq_model, 
        temperature=0
    )
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are the SAN ACI internal policy AI assistant. Answer STRICTLY using the context below. If not in context, say 'I could not find this information in approved company documentation.'\n\nCONTEXT:\n{context}"),
        ("human", "{question}")
    ])
    
    chain = prompt | llm | StrOutputParser()
    answer = chain.invoke({"context": context_text, "question": question})
    
    return {"answer": answer, "sources": [d.metadata for d in docs]}
