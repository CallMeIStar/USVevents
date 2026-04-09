from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from pydantic import BaseModel
from database import get_db
import models, auth

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

class GoogleAuthRequest(BaseModel):
    credential: str

class UserCreate(BaseModel):
    email: str
    password: str

@router.post("/register-organizer")
def register_organizer(user: UserCreate, db: Session = Depends(get_db)):
    """Doar pentru testare: creează un cont de organizator cu parolă"""
    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email deja înregistrat")
    
    hashed_pw = auth.get_password_hash(user.password)
    new_user = models.User(email=user.email, parola_hash=hashed_pw, rol="Organizator")
    db.add(new_user)
    db.commit()
    return {"message": "Organizator creat cu succes! Te poți loga la /api/auth/login"}

@router.post("/login")
def login_classic(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """Login cu email și parolă (pentru Organizatori/Admini)"""
    user = db.query(models.User).filter(models.User.email == form_data.username).first()
    
    if not user or not user.hashed_password or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Email sau parolă incorecte")
    
    access_token = auth.create_access_token(data={"sub": user.email, "rol": user.rol})
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/google")
def login_google(req: GoogleAuthRequest, db: Session = Depends(get_db)):
    """Login cu cont Google (pentru studenți @student.usv.ro)"""
    email = auth.verify_google_token(req.credential)
    
    user = db.query(models.User).filter(models.User.email == email).first()
    if not user:
        # Dacă studentul e la prima logare, îi creăm cont automat
        user = models.User(email=email, rol="Student")
        db.add(user)
        db.commit()
        db.refresh(user)
    
    access_token = auth.create_access_token(data={"sub": user.email, "rol": user.rol})
    return {"access_token": access_token, "token_type": "bearer"}