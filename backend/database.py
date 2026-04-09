from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Baza de date va fi salvată într-un fișier local numit "events.db"
SQLALCHEMY_DATABASE_URL = "sqlite:///./events.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

# Dependență pentru a oferi acces la baza de date în endpoint-uri
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()