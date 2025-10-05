from pydantic import BaseModel, EmailStr

class NLPDataInput(BaseModel):
    text: list[str]
    user_id: EmailStr

class ImageDataInput(BaseModel):
    url: list[str]
    user_id: EmailStr

class NLPDataOutput(BaseModel):
    model_name: str
    text: list[str]
    target: list[str]
    score: list[float]
    prediction_time: int

class ImageDataOutput(BaseModel):
    model_name: str
    url: list[str]
    target: list[str]
    score: list[float]
    prediction_time: int