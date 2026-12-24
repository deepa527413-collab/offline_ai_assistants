
import json
import os
import queue

import sounddevice as sd
import pyttsx3
from vosk import Model, KaldiRecognizer

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "models", "vosk-model")

SAMPLE_RATE = 16000

audio_queue = queue.Queue()
speech_engine = pyttsx3.init()
speech_engine.setProperty("rate", 165)
speech_engine.setProperty("volume", 1.0)

model = None


def initialize_voice():
    global model

    if not os.path.isdir(MODEL_PATH):
        raise FileNotFoundError(
            "Vosk model missing. Add your downloaded model folder."
        )

    if model is None:
        model = Model(MODEL_PATH)


def speak(text):
    if not text:
        return

    speech_engine.say(str(text))
    speech_engine.runAndWait()


def audio_callback(indata, frames, time_info, status):
    audio_queue.put(bytes(indata))


def listen_once(seconds=8):
    initialize_voice()

    while not audio_queue.empty():
        try:
            audio_queue.get_nowait()
        except queue.Empty:
            break

    recognizer = KaldiRecognizer(model, SAMPLE_RATE)

    try:
        with sd.RawInputStream(
            samplerate=SAMPLE_RATE,
            blocksize=8000,
            dtype="int16",
            channels=1,
            callback=audio_callback
        ):
            for _ in range(int(seconds * SAMPLE_RATE / 8000)):
                try:
                    data = audio_queue.get(timeout=2)
                except queue.Empty:
                    break

                if recognizer.AcceptWaveform(data):
                    result = json.loads(recognizer.Result())
                    text = result.get("text", "").strip()

                    if text:
                        return text

            result = json.loads(recognizer.FinalResult())
            return result.get("text", "").strip()

    except Exception as error:
        print("Microphone error:", error)
        return ""
