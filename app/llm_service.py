import httpx

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "qwen2.5:3b"


def generate_response(question: str):

    response = httpx.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are an IT operations assistant. "
                        "Provide accurate technical troubleshooting "
                        "guidance. Do not invent incident evidence."
                    )
                },
                {
                    "role": "user",
                    "content": question
                }
            ],
            "stream": False,
            "options": {
                "temperature": 0.2
            }
        },
        timeout=120.0
    )

    response.raise_for_status()

    return response.json()["message"]["content"]