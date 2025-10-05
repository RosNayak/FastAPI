from scripts.data_model import NLPDataInput, NLPDataOutput
from scripts import s3
from fastapi import FastAPI
import uvicorn
import os
import time
import torch
from transformers import pipeline

app = FastAPI()

force_download = True

model_name = "sentiment_analysis"
local_path = "model/" + model_name
if not os.path.isdir(local_path) or force_download:
    s3.download_dir(local_path, model_name)

device = torch.device("cuda") if torch.cuda.is_available() else torch.device("cpu")
model = pipeline("text-classification", model_name=local_path, device=device)

@app.get("/")
def read_root():
    return "Hello"

@app.post("/api/v1/sentiment")
def sentiment(data: NLPDataInput):
    start = time.time()
    output = model(data.text)
    prediction_time = int((time.time() - start)*1000)
    labels = [pred['label'] for pred in output]
    scores = [pred['score'] for pred in output]

    result = NLPDataOutput(
        model_name="sentiment_analysis",
        text=data.text,
        target=labels,
        score=scores,
        prediction_time=prediction_time
    )

    return output

if __name__=="__main__":
    uvicorn.run(app=app, port=8000)