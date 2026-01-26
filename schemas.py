from pydantic import BaseModel

class TasksModel(BaseModel):
    name : str
    description : str
    
class UserLoginModel(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str
    user_id: int
    username: str