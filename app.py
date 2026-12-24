
from flask import Flask, render_template, request, jsonify
from assistant import process_command
from database import (
    initialize_db,
    save_history,
    get_history,
    save_note,
    get_notes,
    update_note,
    delete_note
)

app = Flask(__name__)
app.secret_key = "offline-assistant-secret"

initialize_db()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/ask", methods=["POST"])
def ask():
    data = request.get_json(silent=True) or {}
    message = data.get("message", "").strip()

    if not message:
        return jsonify({"error": "Please enter a message."}), 400

    try:
        reply = process_command(message)
        save_history(message, reply)
        return jsonify({"reply": reply})
    except Exception as error:
        return jsonify({"error": str(error)}), 500


@app.route("/history")
def history():
    return jsonify([
        {
            "user": row[0],
            "assistant": row[1],
            "created_at": row[2]
        }
        for row in get_history()
    ])


@app.route("/notes", methods=["GET"])
def notes():
    return jsonify([
        {
            "id": row[0],
            "note": row[1],
            "created_at": row[2]
        }
        for row in get_notes()
    ])


@app.route("/notes", methods=["POST"])
def add_note():
    data = request.get_json(silent=True) or {}
    note = data.get("note", "").strip()

    if not note:
        return jsonify({"error": "Note cannot be empty"}), 400

    save_note(note)
    return jsonify({"message": "Note saved successfully"}), 201


@app.route("/notes/<int:note_id>", methods=["PUT"])
def edit_note(note_id):
    data = request.get_json(silent=True) or {}
    new_note = data.get("note", "").strip()

    if not new_note:
        return jsonify({"error": "Note cannot be empty"}), 400

    updated = update_note(note_id, new_note)

    if not updated:
        return jsonify({"error": "Note not found"}), 404

    return jsonify({"message": "Note updated successfully"})


@app.route("/notes/<int:note_id>", methods=["DELETE"])
def remove_note(note_id):
    deleted = delete_note(note_id)

    if not deleted:
        return jsonify({"error": "Note not found"}), 404

    return jsonify({"message": "Note deleted successfully"})


if __name__ == "__main__":
    app.run(debug=True)