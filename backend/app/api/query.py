import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.models.database import get_db
from app.models.user import User, AuditLog
from app.core.security import get_current_active_user, ROLE_LEVELS
from app.services.llm import query_policy

router = APIRouter()

class QueryRequest(BaseModel):
    question: str

class QueryResponse(BaseModel):
    answer: str
    sources: list[dict]

@router.post("/query", response_model=QueryResponse)
def handle_query(request: QueryRequest, current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    user_level = ROLE_LEVELS.get(current_user.role, 1)
    
    try:
        # Simple call to the founder-style RAG logic
        result = query_policy(request.question, user_level, db)
        
        # Log to audit DB to prevent data leakage silently
        audit_log = AuditLog(
            user_id=current_user.id,
            query=request.question,
            documents_retrieved=json.dumps(result["sources"])
        )
        db.add(audit_log)
        db.commit()
        
        return QueryResponse(answer=result["answer"], sources=result["sources"])
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
