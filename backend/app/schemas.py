#Used for data validation to ensure data has the correct format
from pydantic import BaseModel
from typing import List

class UserRequest(BaseModel):
    session_id:str
    #user_id:int
    message:str


class AIResponse(BaseModel):
    session_id:str
    response:str