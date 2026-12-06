import numpy as np
import onnxruntime as ort
from fastapi import FastAPI
from pydantic import BaseModel
from tokenizers import Tokenizer

tokenizer = Tokenizer.from_file("tokenizer.json")
tokenizer.no_padding()

options = ort.SessionOptions()
options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_DISABLE_ALL
session = ort.InferenceSession("model_optimized.onnx", sess_options=options, providers=["CPUExecutionProvider"])

app = FastAPI()


class Request(BaseModel):
    text: str


@app.post("/embed")
def embed(request: Request):
    encoding = tokenizer.encode(request.text)
    inputs = {
        "input_ids": np.array([encoding.ids], dtype=np.int64),
        "attention_mask": np.array([encoding.attention_mask], dtype=np.int64),
    }
    outputs = session.run(None, inputs)
    embedding = outputs[0].mean(axis=1)[0]
    return {"embedding": embedding.tolist()}
