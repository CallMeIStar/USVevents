from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
import models, schemas, auth, database
from datetime import datetime

router = APIRouter(prefix="/api/events", tags=["Events"])

@router.get("/", response_model=List[schemas.EventOut])
def list_events(
    categorie: Optional[int] = None, 
    status: str = "Publicat",
    db: Session = Depends(database.get_db)
):
    query = db.query(models.Event).filter(models.Event.status == status)
    if categorie:
        query = query.filter(models.Event.categorie_id == categorie)
    return query.all()

@router.post("/", response_model=schemas.EventOut)
def create_event(
    event_data: schemas.EventCreate, 
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_organizer)
):
    new_event = models.Event(**event_data.model_dump(), organizator_id=current_user.id)
    db.add(new_event)
    db.commit()
    db.refresh(new_event)
    return new_event

@router.post("/register")
def register_to_event(
    reg_data: schemas.RegistrationCreate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    # Verifică dacă mai sunt locuri
    event = db.query(models.Event).filter(models.Event.id == reg_data.eveniment_id).first()
    count = db.query(models.Registration).filter(models.Registration.eveniment_id == event.id).count()
    
    status = "Inscris"
    if event.limita_participanti and count >= event.limita_participanti:
        status = "Lista_Asteptare"

    new_reg = models.Registration(
        student_id=current_user.id,
        eveniment_id=event.id,
        data_inscriere=datetime.now(),
        status_inscriere=status
    )
    db.add(new_reg)
    db.commit()
    return {"message": "Înregistrare reușită", "status": status}