from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta
from app.models.database import get_db
from app.models.user import User
from app.core.security import verify_password, create_access_token, get_password_hash
from app.core.config import settings

router = APIRouter()

@router.post("/login")
def login_for_access_token(db: Session = Depends(get_db), form_data: OAuth2PasswordRequestForm = Depends()):
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username, "role": user.role}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer", "role": user.role}

@router.post("/register-admin")
def register_admin(db: Session = Depends(get_db)):
    """Initial setup endpoint to create the CEO/Admin user."""
    user = db.query(User).filter(User.username == "admin").first()
    if user:
        return {"msg": "Admin already exists"}
    
    hashed_password = get_password_hash("admin123") # Default password
    db_user = User(username="admin", email="admin@sanaci.com", hashed_password=hashed_password, role="CEO/Admin")
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return {"msg": "Admin user created successfully", "username": "admin", "password": "admin123"}
