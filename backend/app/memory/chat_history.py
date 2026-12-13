from sqlalchemy.orm import Session

from backend.app.memory.database_models import ChatMessage


def get_history(db: Session, session_id: str):

    history = db.query(ChatMessage).filter(
        ChatMessage.session_id == session_id
    ).order_by(ChatMessage.id.asc()).all()

    return [
        {"role": message.role, "content": message.content}
        for message in history
    ]


def save_chat_message(db: Session, session_id: str, role: str, content: str):

    message = ChatMessage(
        session_id=session_id,
        role=role,
        content=content
    )

    db.add(message)
    db.commit()
    db.refresh(message)

    return message