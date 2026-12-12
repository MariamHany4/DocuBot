from fastapi import APIRouter

from app.schemas import AIResponse,UserRequest
from retrieval.retriever import retrieve

router=APIRouter()

@router.post('/chat/',response_model=AIResponse)
def sendMessage(query:UserRequest):
    return retrieve(query)


