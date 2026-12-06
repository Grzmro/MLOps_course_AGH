import torch
from fastapi import FastAPI
from pydantic import BaseModel
from transformers import AutoModel, AutoTokenizer

tokenizer = AutoTokenizer.from_pretrained("model")
model = AutoModel.from_pretrained("model")
model.eval()
compiled_model = torch.compile(model)

with torch.inference_mode():
    compiled_model(**tokenizer("Warm-up text", return_tensors="pt"))

app = FastAPI()


class Request(BaseModel):
    text: str


@app.post("/embed")
def embed(request: Request):
    inputs = tokenizer(request.text, padding=True, truncation=True, return_tensors="pt")
    with torch.inference_mode():
        outputs = compiled_model(**inputs)
    embedding = outputs.last_hidden_state.mean(dim=1)[0]
    return {"embedding": embedding.tolist()}
