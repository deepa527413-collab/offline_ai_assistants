
import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3.2:3b"


def ask_local_ai(message):
    payload = {
        "model": MODEL_NAME,
        "prompt": (
            "You are a helpful offline AI assistant. "
            "Answer clearly and simply. "
            "User question: " + message
        ),
        "stream": False
    }

    try:
        response = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=1000
        )

        response.raise_for_status()
        data = response.json()

        return data.get(
            "response",
            "I could not generate an answer."
        ).strip()

    except requests.exceptions.ConnectionError:
        return "Please start Ollama on your laptop."

    except requests.exceptions.Timeout:
        return "The AI is taking too long. Try again."

    except requests.exceptions.RequestException:
        return "Unable to connect to local AI."


def check_ai_status():
    try:
        response = requests.get(
            "http://localhost:11434/api/tags",
            timeout=100
        )

        response.raise_for_status()

        models = response.json().get("models", [])

        available = any(
            model.get("name", "").startswith("llama3.2:3b")
            for model in models
        )

        return {
            "running": True,
            "model_available": available
        }

    except requests.exceptions.RequestException:
        return {
            "running": False,
            "model_available": False
        }
