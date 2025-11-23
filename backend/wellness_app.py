from flask import Flask, request, jsonify
from flask_cors import CORS
import json
from datetime import datetime

app = Flask(__name__)
CORS(app)

LOG_FILE = "wellness_log.json"

def load_logs():
    try:
        with open(LOG_FILE, "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def save_log(entry):
    logs = load_logs()
    logs.append(entry)
    with open(LOG_FILE, "w") as f:
        json.dump(logs, f, indent=2)

def get_last_entry():
    logs = load_logs()
    return logs[-1] if logs else None

conversation_state = {
    'mood': '',
    'energy': '',
    'stress': '',
    'objectives': [],
    'done': False
}

questions = [
    ('mood', "How are you feeling today?"),
    ('energy', "What's your energy like today?"),
    ('stress', "Anything stressing you out right now?"),
    ('objectives', "What are 1–3 things you'd like to get done today? (comma separated)")
]

@app.route('/checkin', methods=['POST'])
def handle_checkin():
    data = request.json
    answer = data.get('answer', '').strip()
    update_key = data.get('update_key', '')

    if data.get('reset', False):
        for k in conversation_state:
            conversation_state[k] = '' if isinstance(conversation_state[k], str) else []
        conversation_state['done'] = False

    if update_key:
        if update_key == 'objectives':
            conversation_state['objectives'] = [x.strip() for x in answer.split(",") if x.strip()]
        else:
            conversation_state[update_key] = answer

    for key, question in questions:
        if key == 'objectives' and (not conversation_state[key] or len(conversation_state[key]) == 0):
            next_key = key
            next_question = question
            break
        elif not conversation_state[key]:
            next_key = key
            next_question = question
            break
    else:
        next_key, next_question = None, None

    last = get_last_entry()
    if not update_key and not answer:
        if last:
            return jsonify({
                'question': f"Last time you shared feeling '{last['mood']}', with energy '{last['energy']}', and wanted to '{'. '.join(last['objectives'])}'. How is today?",
                'order_state': conversation_state,
                'update_key': 'mood',
                'done': False
            })
        else:
            next_key, next_question = questions[0]
            return jsonify({
                'question': next_question,
                'order_state': conversation_state,
                'update_key': next_key,
                'done': False
            })

    if not next_key:
        entry = {
            'date': datetime.now().strftime('%Y-%m-%d %H:%M'),
            'mood': conversation_state['mood'],
            'energy': conversation_state['energy'],
            'stress': conversation_state['stress'],
            'objectives': conversation_state['objectives'],
            'summary': f"Mood: {conversation_state['mood']}. Energy: {conversation_state['energy']}. Goals: {'. '.join(conversation_state['objectives'])}."
        }
        save_log(entry)
        conversation_state['done'] = True
        recap = (
            f"Recap: Mood '{entry['mood']}'. Energy '{entry['energy']}'. "
            f"Main goals: {'. '.join(entry['objectives'])}.<br>"
            "<span style='color:#28703a'>Remember: break big goals into smaller steps and take short breaks today!</span>"
        )
        return jsonify({
            'question': recap + " Does this sound right?",
            'order_state': conversation_state,
            'entry': entry,
            'done': True
        })
    else:
        return jsonify({
            'question': next_question,
            'order_state': conversation_state,
            'update_key': next_key,
            'done': False
        })

@app.route('/')
def index():
    return "<h2>Wellness Companion Agent API is running.</h2>"

if __name__ == "__main__":
    app.run(debug=True)
