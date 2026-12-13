#Database Models
from sqlalchemy import Column, Integer, String, Text

from backend.app.memory.database import Base


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True)
    session_id = Column(String)
    role = Column(String)
    content = Column(Text)