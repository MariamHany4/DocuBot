#Used for data validation to ensure data has the correct format
from pydantic import BaseModel

class UserRequest(BaseModel):
    #chat_id:int
    #user_id:int
    message:str


class AIResponse(BaseModel):
    #chat_id:int
    response:str