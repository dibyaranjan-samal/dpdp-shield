from fastapi import FastAPI
from pydantic import BaseModel

from masker import mask_text


app = FastAPI()


class ChatRequest(BaseModel):
    message: str


def fake_ai(message: str) -> str:
    return f"Fake AI received: {message}"


@app.post("/chat")
def chat(request: ChatRequest):
    masked = mask_text(request.message)
    return {"masked_text": masked, "reply": fake_ai(masked)}
