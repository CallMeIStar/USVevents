from fastapi import FastAPI
from database import engine, Base
from routers import auth_router, events_router, feedback_router
from fastapi.middleware.cors import CORSMiddleware

# Crearea tabelelor conform ER Diagram
Base.metadata.create_all(bind=engine)

app = FastAPI(title="USV Events API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(events_router.router)
app.include_router(feedback_router.router)