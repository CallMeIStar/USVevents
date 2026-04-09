from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional

class EventBase(BaseModel):
    titlu: str
    descriere: str
    data_start: datetime
    data_sfarsit: datetime
    modalitate_participare: str
    categorie_id: int
    locatie_id: int
    necesita_bilet: bool = False
    limita_participanti: Optional[int] = None

class EventCreate(EventBase):
    pass

class EventOut(EventBase):
    id: int
    status: str
    class Config: from_attributes = True

class FeedbackCreate(BaseModel):
    eveniment_id: int
    rating: int
    comentariu: str

class RegistrationCreate(BaseModel):
    eveniment_id: int