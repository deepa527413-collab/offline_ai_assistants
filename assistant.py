

import ast
import operator
import json
import urllib.request
import urllib.error

from datetime import datetime
from database import save_note


# =====================================
# OLLAMA CONFIGURATION
# =====================================

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3.2:3b"


# =====================================
# SAFE CALCULATOR
# =====================================

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.USub: operator.neg
}


def safe_calculate(expression):

    def evaluate(node):

        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value

        if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
            return OPERATORS[type(node.op)](
                evaluate(node.left),
                evaluate(node.right)
            )

        if isinstance(node, ast.UnaryOp) and type(node.op) in OPERATORS:
            return OPERATORS[type(node.op)](
                evaluate(node.operand)
            )

        raise ValueError("Invalid calculation")

    tree = ast.parse(expression, mode="eval")

    return evaluate(tree.body)


# =====================================
# OLLAMA AI RESPONSE
# =====================================

def ask_ollama(message):

    prompt = f"""
You are a helpful personal offline AI assistant.

Instructions:
1. Understand and answer the user's question.
2. If the user speaks Tamil, reply in Tamil.
3. If the user speaks English, reply in English.
4. If the user uses Tamil and English together, understand both.
5. Give clear, friendly and useful answers.
6. Do not claim internet access.
7. Keep answers easy to understand.

User message: {message}

Assistant:
"""

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False
    }

    data = json.dumps(payload).encode("utf-8")

    request = urllib.request.Request(
        OLLAMA_URL,
        data=data,
        headers={
            "Content-Type": "application/json"
        },
        method="POST"
    )

    try:

        with urllib.request.urlopen(request, timeout=120) as response:

            result = json.loads(
                response.read().decode("utf-8")
            )

        reply = result.get("response", "").strip()

        if reply:
            return reply

        return "Sorry, AI could not generate a response."

    except urllib.error.URLError:
        return (
            "Cannot connect to Ollama. "
            "Please check whether Ollama is running."
        )

    except Exception as error:
        return "AI Error: " + str(error)


# =====================================
# MAIN COMMAND PROCESSOR
# =====================================

def process_command(message):

    text = message.lower().strip()

    if not text:
        return "Please enter a message."

    # Greeting
    if text in ["hello", "hi", "hey", "வணக்கம்"]:
        return ask_ollama(message)

    # Time
    if "time" in text or "நேரம்" in text:
        return (
            "Current time is "
            + datetime.now().strftime("%I:%M %p")
        )

    # Date
    if "date" in text or "தேதி" in text:
        return (
            "Today's date is "
            + datetime.now().strftime("%d-%m-%Y")
        )

    # Calculator
    if text.startswith("calculate "):

        expression = text.replace("calculate ", "", 1)

        try:
            result = safe_calculate(expression)
            return f"The answer is {result}"

        except Exception:
            return "Sorry, I could not calculate that."

    # Notes
    if text.startswith("note "):

        note = message[5:].strip()

        if note:
            save_note(note)
            return "Your note has been saved."

        return "Please tell me what note to save."

    # Name
    if "your name" in text:
        return "I am your Offline AI Voice Assistant."

    # Help
    if "help" in text:
        return (
            "You can ask me questions, check time and date, "
            "calculate numbers, or save notes."
        )

    # All other questions go to Ollama
    return ask_ollama(message)
