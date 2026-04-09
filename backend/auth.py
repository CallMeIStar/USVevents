from datetime import datetime, timedelta
from jose import jwt, JWTError
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests
from sqlalchemy.orm import Session
import models
from database import get_db

SECRET_KEY = ""
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 120
GOOGLE_CLIENT_ID = "" # Vei pune ID-ul tău din Google Cloud aici

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def verify_google_token(token: str):
    """Validează tokenul Google și extrage emailul studentului."""
    try:
        # REPLACE THIS with your actual Google Client ID
        REAL_GOOGLE_CLIENT_ID = ""
        
        # This contacts Google to verify the token sent from Flutter
        idinfo = id_token.verify_oauth2_token(token, google_requests.Request(), REAL_GOOGLE_CLIENT_ID)
        
        email = idinfo.get("email")
        if not email or not email.endswith("@student.usv.ro"):
            raise ValueError("Acces permis doar utilizatorilor @student.usv.ro")
        return email
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=401, detail="Token Google invalid")
def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    """Extrage userul curent din baza de date folosind tokenul JWT."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise HTTPException(status_code=401, detail="Token invalid")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token invalid sau expirat")
    
    user = db.query(models.User).filter(models.User.email == email).first()
    if user is None:
        raise HTTPException(status_code=401, detail="Utilizatorul nu a fost găsit")
    return user

def get_current_organizer(current_user: models.User = Depends(get_current_user)):
    """Dependență pentru a proteja rutele care necesită rol de organizator."""
    if current_user.role not in["organizer", "admin"]:
        raise HTTPException(status_code=403, detail="Privilegii insuficiente. Necesită rol de organizator.")
    return current_user