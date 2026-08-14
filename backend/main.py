from fastapi import FastAPI
from fastapi.responses import StreamingResponse
import requests
import json
import uuid

app = FastAPI()

OLLAMA_CHAT_URL = "[YOUR_OLLAMA_URL]"

conversations = {}

MAX_MESSAGES = 20


@app.post("/chat")
def chat(data: dict):
    user_message = data.get("message", "")
    session_id = data.get("session_id")

    if not session_id:
        session_id = str(uuid.uuid4())

    if session_id not in conversations:
        conversations[session_id] = []

    messages = conversations[session_id]

    messages.append({
        "role": "user",
        "content": user_message
    })

    conversations[session_id] = messages[-MAX_MESSAGES:]

    def generate_stream():
        assistant_reply = ""

        response = requests.post(
            OLLAMA_CHAT_URL,
            json={
                "model": "qwen2.5:3b",
                "messages": conversations[session_id],
                "stream": True
            },
            stream=True,
            timeout=300
        )

        for line in response.iter_lines():
            if not line:
                continue

            try:
                chunk = json.loads(line.decode("utf-8"))

                if "message" in chunk:
                    token = chunk["message"].get("content", "")

                    if token:
                        assistant_reply += token

                        yield json.dumps({
                            "type": "token",
                            "content": token
                        }) + "\n"

            except Exception:
                pass

        conversations[session_id].append({
            "role": "assistant",
            "content": assistant_reply
        })

        yield json.dumps({
            "type": "done",
            "session_id": session_id
        }) + "\n"

    return StreamingResponse(
        generate_stream(),
        media_type="application/x-ndjson"
    )