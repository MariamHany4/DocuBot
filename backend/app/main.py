#main fastapi app

from fastapi import FastAPI,status,HTTPException
from routes.chat_route import router as chat_router
from routes.ingestion_route import router as ingestion_router

app=FastAPI()

app.include_router(chat_router)
app.include_router(ingestion_router)