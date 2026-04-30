from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.models.database import get_db
from app.models.user import User, AuditLog, SystemConfig
from app.core.security import get_admin_user
from app.ingestion.parser import ingest_file
import os

router = APIRouter()

class ConfigUpdate(BaseModel):
    groq_api_key: str
    groq_model: str

def set_config(db: Session, key: str, value: str):
    rec = db.query(SystemConfig).filter(SystemConfig.key == key).first()
    if rec:
        rec.value = value
    else:
        db.add(SystemConfig(key=key, value=value))

def get_config(db: Session, key: str, default: str = ""):
    rec = db.query(SystemConfig).filter(SystemConfig.key == key).first()
    return rec.value if rec else default

@router.get("/config")
def get_system_config(db: Session = Depends(get_db), current_user: User = Depends(get_admin_user)):
    # Mask API key for security
    api_key = get_config(db, "GROQ_API_KEY")
    masked_key = f"{api_key[:8]}...{api_key[-4:]}" if len(api_key) > 12 else ""
    
    return {
        "groq_api_key": masked_key,
        "groq_model": get_config(db, "GROQ_MODEL", "llama3-70b-8192")
    }

@router.post("/config")
def update_system_config(config: ConfigUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_admin_user)):
    # Only update if a real key is provided (not the masked one)
    if "..." not in config.groq_api_key and config.groq_api_key.strip():
        set_config(db, "GROQ_API_KEY", config.groq_api_key.strip())
        
    set_config(db, "GROQ_MODEL", config.groq_model.strip())
    db.commit()
    return {"message": "Configuration updated successfully"}

@router.post("/reindex")
def trigger_reindex(background_tasks: BackgroundTasks, db: Session = Depends(get_db), current_user: User = Depends(get_admin_user)):
    file_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data", "SAN_ACI_Rules_and_Regulations.txt")
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Documentation file not found in data folder")
    
    background_tasks.add_task(ingest_file, file_path)
    return {"message": "Re-indexing started in background"}

@router.get("/audit-logs")
def get_audit_logs(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user: User = Depends(get_admin_user)):
    logs = db.query(AuditLog).order_by(AuditLog.timestamp.desc()).offset(skip).limit(limit).all()
    return logs
