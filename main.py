from typing import Union
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def read_root():
    return {"Hello": "World!!"}

@app.get("/items/{itemid}")
def read_item(itemid: int, q: Union[str, None] = None):
    return {"item_id": itemid, "query": q}

@app.get("/sentiment/{text}")
def read_item(text: str, user_id: Union[str, None] = None):
    return {"text": text, "sentiment": "positive", "user_id": user_id}