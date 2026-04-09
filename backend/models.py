from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean, Float, Table, Enum, JSON
from sqlalchemy.orm import relationship
from database import Base
import enum

# Tabelă de legătură Many-to-Many între Evenimente și Sponsori
event_sponsors = Table(
    "event_sponsors",
    Base.metadata,
    Column("event_id", Integer, ForeignKey("evenimente.id"), primary_key=True),
    Column("sponsor_id", Integer, ForeignKey("sponsori.id"), primary_key=True),
)

class User(Base):
    __tablename__ = "utilizatori"
    id = Column(Integer, primary_key=True, index=True)
    nume = Column(String)
    email = Column(String, unique=True, index=True)
    parola_hash = Column(String, nullable=True)
    oauth_id = Column(String, nullable=True)
    rol = Column(String, default="Student") # Student, Organizator, Admin
    interese = Column(JSON, nullable=True) # JSON pentru recomandări

    evenimente_organizate = relationship("Event", back_populates="organizator")
    inscrieri = relationship("Registration", back_populates="student")
    feedback_uri = relationship("Feedback", back_populates="student")

class Category(Base):
    __tablename__ = "categorii"
    id = Column(Integer, primary_key=True, index=True)
    nume = Column(String, unique=True) # Academic, Sport, Cariera, Voluntariat
    evenimente = relationship("Event", back_populates="categorie")

class Location(Base):
    __tablename__ = "locatii"
    id = Column(Integer, primary_key=True, index=True)
    nume_locatie = Column(String)
    adresa_sau_link = Column(String)
    evenimente = relationship("Event", back_populates="locatie")

class Event(Base):
    __tablename__ = "evenimente"
    id = Column(Integer, primary_key=True, index=True)
    titlu = Column(String)
    descriere = Column(String)
    data_start = Column(DateTime)
    data_sfarsit = Column(DateTime)
    modalitate_participare = Column(String) # Fizic, Online, Hibrid
    link_inscriere_extern = Column(String, nullable=True)
    cod_qr_url = Column(String, nullable=True)
    necesita_bilet = Column(Boolean, default=False)
    limita_participanti = Column(Integer, nullable=True)
    deadline_inscriere = Column(DateTime, nullable=True)
    status = Column(String, default="Draft") # Draft, In_Validare, Publicat

    organizator_id = Column(Integer, ForeignKey("utilizatori.id"))
    locatie_id = Column(Integer, ForeignKey("locatii.id"))
    categorie_id = Column(Integer, ForeignKey("categorii.id"))

    organizator = relationship("User", back_populates="evenimente_organizate")
    categorie = relationship("Category", back_populates="evenimente")
    locatie = relationship("Location", back_populates="evenimente")
    materiale = relationship("Material", back_populates="eveniment")
    sponsori = relationship("Sponsor", secondary=event_sponsors, back_populates="evenimente")
    inscrieri = relationship("Registration", back_populates="eveniment")
    feedback_uri = relationship("Feedback", back_populates="eveniment")

class Material(Base):
    __tablename__ = "materiale"
    id = Column(Integer, primary_key=True, index=True)
    eveniment_id = Column(Integer, ForeignKey("evenimente.id"))
    titlu_fisier = Column(String)
    url_stocare = Column(String)
    tip_fisier = Column(String) # PDF, Imagine, Prezentare
    dimensiune_kb = Column(Float)
    eveniment = relationship("Event", back_populates="materiale")

class Sponsor(Base):
    __tablename__ = "sponsori"
    id = Column(Integer, primary_key=True, index=True)
    nume = Column(String)
    logo_url = Column(String)
    evenimente = relationship("Event", secondary=event_sponsors, back_populates="sponsori")

class Registration(Base):
    __tablename__ = "inscrieri"
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("utilizatori.id"))
    eveniment_id = Column(Integer, ForeignKey("evenimente.id"))
    data_inscriere = Column(DateTime)
    status_inscriere = Column(String) # Inscris, Lista_Asteptare, Abandonat

    student = relationship("User", back_populates="inscrieri")
    eveniment = relationship("Event", back_populates="inscrieri")
    bilet = relationship("Ticket", back_populates="inscriere", uselist=False)

class Ticket(Base):
    __tablename__ = "bilete"
    id = Column(Integer, primary_key=True, index=True)
    inscriere_id = Column(Integer, ForeignKey("inscrieri.id"))
    token_validare = Column(String, unique=True)
    a_participat = Column(Boolean, default=False)
    inscriere = relationship("Registration", back_populates="bilet")

class Feedback(Base):
    __tablename__ = "feedback"
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("utilizatori.id"))
    eveniment_id = Column(Integer, ForeignKey("evenimente.id"))
    rating = Column(Integer) # 1-5
    comentariu = Column(String)
    sentiment_score = Column(Float) # Pentru analiza sentimentelor AI
    student = relationship("User", back_populates="feedback_uri")
    eveniment = relationship("Event", back_populates="feedback_uri")