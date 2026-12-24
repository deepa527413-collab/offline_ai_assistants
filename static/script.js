

// =====================================
// OFFLINE AI ASSISTANT - SCRIPT.JS
// =====================================

const chatBox = document.getElementById("chatBox");
const input = document.getElementById("messageInput");
const micButton = document.getElementById("micButton");
const micStatus = document.getElementById("micStatus");

let recognition = null;
let isListening = false;

// =====================================
// VOICE OUTPUT
// =====================================

function speakText(text) {
    if (!("speechSynthesis" in window)) {
        console.log("Speech output not supported");
        return;
    }

    window.speechSynthesis.cancel();

    const speech = new SpeechSynthesisUtterance(text);

    speech.lang = /[\u0B80-\u0BFF]/.test(text)
        ? "ta-IN"
        : "en-IN";

    speech.rate = 1;
    speech.pitch = 1;
    speech.volume = 1;

    window.speechSynthesis.speak(speech);
}

// =====================================
// ADD CHAT MESSAGE
// =====================================

function addMessage(text, type) {
    const message = document.createElement("div");

    message.className = "message " + type;
    message.textContent = text;

    chatBox.appendChild(message);
    chatBox.scrollTop = chatBox.scrollHeight;

    if (type === "bot") {
        speakText(text);
    }
}

// =====================================
// SAFE JSON RESPONSE
// =====================================

async function readJSON(response) {
    const contentType =
        response.headers.get("content-type") || "";

    if (!contentType.includes("application/json")) {
        throw new Error(
            "Invalid server response. Check Flask API."
        );
    }

    return await response.json();
}

// =====================================
// SEND CHAT MESSAGE
// =====================================

async function sendMessage() {
    const message = input.value.trim();

    if (!message) return;

    addMessage(message, "user");

    input.value = "";

    const sendButton =
        document.querySelector(".input-area button");

    sendButton.disabled = true;

    try {
        const response = await fetch("/ask", {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                message: message
            })
        });

        const data = await readJSON(response);

        if (!response.ok) {
            throw new Error(
                data.error || "Chat request failed"
            );
        }

        addMessage(
            data.reply || "No reply received.",
            "bot"
        );

    } catch (error) {
        addMessage(
            "Error: " + error.message,
            "bot"
        );

        console.error(error);

    } finally {
        sendButton.disabled = false;
        input.focus();
    }
}

// =====================================
// VOICE INPUT - TAMIL + ENGLISH
// =====================================

function startVoice() {

    const SpeechRecognition =
        window.SpeechRecognition ||
        window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
        micStatus.textContent =
            "Speech recognition not supported. Try Chrome.";
        return;
    }

    if (isListening) {
        recognition.stop();
        return;
    }

    recognition = new SpeechRecognition();

    // Change language here if needed
    recognition.lang = "tn-IN";

    recognition.continuous = false;
    recognition.interimResults = false;

    recognition.onstart = function() {
        isListening = true;
        micButton.disabled = false;
        micStatus.textContent =
            "Listening... Speak now.";
    };

    recognition.onresult = function(event) {

        const voiceText =
            event.results[0][0].transcript;

        micStatus.textContent =
            "You said: " + voiceText;

        input.value = voiceText;

        sendMessage();
    };

    recognition.onerror = function(event) {

        micStatus.textContent =
            "Voice error: " + event.error;

        console.error("Voice error:", event.error);
    };

    recognition.onend = function() {

        isListening = false;
        micButton.disabled = false;
    };

    try {
        recognition.start();
    } catch (error) {
        isListening = false;
        micButton.disabled = false;
        micStatus.textContent = error.message;
    }
}

// =====================================
// SHOW SECTIONS
// =====================================

function showSection(section) {

    document.getElementById("chatSection")
        .classList.add("hidden");

    document.getElementById("historySection")
        .classList.add("hidden");

    document.getElementById("notesSection")
        .classList.add("hidden");

    if (section === "chat") {

        document.getElementById("chatSection")
            .classList.remove("hidden");
    }

    if (section === "history") {

        document.getElementById("historySection")
            .classList.remove("hidden");

        loadHistory();
    }

    if (section === "notes") {

        document.getElementById("notesSection")
            .classList.remove("hidden");

        loadNotes();
    }
}

// =====================================
// LOAD HISTORY
// =====================================

async function loadHistory() {

    const container =
        document.getElementById("historyList");

    container.textContent = "Loading...";

    try {

        const response = await fetch("/history");

        const records = await readJSON(response);

        if (!response.ok) {
            throw new Error("History loading failed");
        }

        container.replaceChildren();

        if (!records.length) {
            container.textContent =
                "No conversations yet.";
            return;
        }

        records.forEach(item => {

            const card = document.createElement("div");
            card.className = "record";

            const user = document.createElement("p");
            user.textContent = "You: " + item.user;

            const answer = document.createElement("p");
            answer.textContent =
                "Assistant: " + item.assistant;

            const date = document.createElement("small");
            date.textContent = item.created_at || "";

            card.append(user, answer, date);

            container.appendChild(card);
        });

    } catch (error) {

        container.textContent =
            "Could not load history: " + error.message;

        console.error(error);
    }
}

// =====================================
// LOAD NOTES
// =====================================

async function loadNotes() {

    const container =
        document.getElementById("notesList");

    container.textContent = "Loading...";

    try {

        const response = await fetch("/notes");

        const notes = await readJSON(response);

        if (!response.ok) {
            throw new Error("Notes loading failed");
        }

        container.replaceChildren();

        if (!notes.length) {
            container.textContent =
                "No notes saved yet.";
            return;
        }

        notes.forEach(item => {

            const card = document.createElement("div");
            card.className = "record";

            const note = document.createElement("p");
            note.textContent = item.note;

            const date = document.createElement("small");
            date.textContent = item.created_at || "";

            card.append(note, date);

            container.appendChild(card);
        });

    } catch (error) {

        container.textContent =
            "Could not load notes: " + error.message;

        console.error(error);
    }
}

// =====================================
// THEME SWITCH
// =====================================

function toggleTheme() {

    document.body.classList.toggle("light");

    const theme =
        document.body.classList.contains("light")
            ? "light"
            : "dark";

    localStorage.setItem("theme", theme);
}

function loadTheme() {

    const theme = localStorage.getItem("theme");

    if (theme === "light") {
        document.body.classList.add("light");
    }
}

// =====================================
// AI STATUS
// =====================================

async function checkStatus() {

    const statusText =
        document.getElementById("statusText");

    try {

        const response = await fetch("/api/status");

        if (!response.ok) {
            throw new Error("Status API unavailable");
        }

        const data = await readJSON(response);

        if (!data.ai || !data.ai.running) {

            statusText.textContent =
                "Ollama is not running.";

        } else if (!data.ai.model_available) {

            statusText.textContent =
                "AI model not installed.";

        } else {

            statusText.textContent =
                "Local AI model is ready.";
        }

    } catch (error) {

        statusText.textContent =
            "Status API not configured.";

        console.log(error);
    }
}

// =====================================
// INITIALIZE
// =====================================

document.addEventListener("DOMContentLoaded", function() {

    loadTheme();
    checkStatus();

    console.log(
        "Offline AI Assistant initialized successfully!"
    );

});
