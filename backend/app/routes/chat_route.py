from fastapi import APIRouter,Depends
from sqlalchemy.orm import Session

from backend.app.schemas import AIResponse,UserRequest
from backend.retrieval.retriever import retrieve

from backend.app.memory.database import get_db
from backend.app.memory.chat_history import get_history,save_chat_message

router=APIRouter()


@router.post('/chat/', response_model=AIResponse)
def sendMessage(query: UserRequest, db: Session = Depends(get_db)):

    session_id = query.session_id
    message = query.message

    print("1. Received message:", message)

    save_chat_message(db, session_id, "user", message)

    chat_history = get_history(db, session_id)
    print("2. Chat history:", chat_history)

    response = retrieve(message, chat_history)

    print("3. Retrieval response:", response)
    print("4. Response type:", type(response))

    save_chat_message(db, session_id, "ai", response)

    result = AIResponse(session_id=session_id, response=response)

    print("5. Final API response:", result.model_dump())

    return result





