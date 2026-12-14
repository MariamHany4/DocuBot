#main fastapi app

from fastapi import FastAPI,status,HTTPException
from backend.app.routes.chat_route import router as chat_router
from backend.app.routes.ingestion_route import router as ingestion_router

from backend.app.memory import database_models
from backend.app import schemas

from backend.app.memory.database import SessionLocal,engine
from backend.core.bm25 import initialize_bm25

from fastapi.middleware.cors import CORSMiddleware

database_models.Base.metadata.create_all(bind=engine)






app=FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
@app.on_event("startup")
def startup_event():
    initialize_bm25()

app.include_router(chat_router)
app.include_router(ingestion_router)
