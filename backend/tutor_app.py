from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import random

app = Flask(__name__)
CORS(app)

COURSE_FILE = "../shared-data/day4_tutor_content.json"  # Valid if run from backend folder
MODES = ["learn", "quiz", "teach_back"]
VOICE_MAP = {
    "learn": "Matthew (Murf Falcon)",
    "quiz": "Alicia (Murf Falcon)",
    "teach_back": "Ken (Murf Falcon)"
}

def load_concepts():
    try:
        with open(COURSE_FILE, "r") as f:
            return json.load(f)
    except Exception as e:
        print("Error loading course file:", e)
        return []

@app.route('/tutor', methods=['POST'])
def tutor_agent():
    data = request.json
    mode = data.get('mode', '').strip().lower()
    answer = data.get('answer', '').strip()
    concept_id = data.get('concept', '')
    reset = data.get('reset', False)

    concepts = load_concepts()
    if not concepts:
        return jsonify({"question": "Concept list is missing.", "done": True})

    # Randomly select a concept at session start/reset, or if concept_id missing
    if reset or not concept_id:
        concept = random.choice(concepts)
    else:
        concept = next((c for c in concepts if c['id'] == concept_id), None) or random.choice(concepts)

    # Greeting/initial prompt, ask for mode
    if reset or not mode or mode not in MODES:
        greeting = "Welcome! I am your active recall coach. Choose a learning mode: 'learn', 'quiz', or 'teach_back'."
        return jsonify({
            "question": greeting,
            "voice": VOICE_MAP["learn"],
            "mode": "",
            "concept": concept['id'],
            "done": False
        })

    # LEARN mode: Show explanation, suggest switching
    if mode == "learn":
        text = (
            f"In 'learn' mode, I'll explain '{concept['title']}': {concept['summary']} "
            "Type 'quiz' or 'teach_back' to switch modes for this concept."
        )
        return jsonify({
            "question": text,
            "voice": VOICE_MAP["learn"],
            "mode": "learn",
            "concept": concept['id'],
            "done": False
        })

    # QUIZ mode: Ask question, respond to answer with feedback
    if mode == "quiz":
        if not answer or answer == "quiz":
            text = (
                f"In 'quiz' mode. Question about '{concept['title']}': {concept['sample_question']} "
                "Type your answer below, or type another mode to switch."
            )
            return jsonify({
                "question": text,
                "voice": VOICE_MAP["quiz"],
                "mode": "quiz",
                "concept": concept['id'],
                "done": False
            })
        else:
            feedback = "Thanks for your answer! Great job, keep it up! You can type 'teach_back', 'learn', or 'reset' for a new concept."
            return jsonify({
                "question": feedback,
                "voice": VOICE_MAP["quiz"],
                "mode": "quiz",
                "concept": concept['id'],
                "done": False
            })

    # TEACH_BACK mode: Ask for explanation, respond with feedback
    if mode == "teach_back":
        if not answer or answer == "teach_back":
            text = (
                f"In 'teach_back' mode, please explain '{concept['title']}' to me. "
                f"{concept['sample_question']} Type your explanation below."
            )
            return jsonify({
                "question": text,
                "voice": VOICE_MAP["teach_back"],
                "mode": "teach_back",
                "concept": concept['id'],
                "done": False
            })
        else:
            feedback = "Thank you for teaching it back! Excellent explanation! You can type 'learn', 'quiz', or 'reset' for another concept."
            return jsonify({
                "question": feedback,
                "voice": VOICE_MAP["teach_back"],
                "mode": "teach_back",
                "concept": concept['id'],
                "done": False
            })

    # Catch-all fallback
    return jsonify({
        "question": "Choose mode: 'learn', 'quiz', or 'teach_back'.",
        "voice": VOICE_MAP["learn"],
        "mode": "",
        "concept": concept['id'],
        "done": False
    })

@app.route('/')
def index():
    return "<h2>Tutor Agent backend is running.</h2>"

if __name__ == "__main__":
    app.run(debug=True)
