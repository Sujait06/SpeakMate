import os
from flask import Flask, request, jsonify, render_template
from dotenv import load_dotenv
import google.generativeai as genai
from nlp_module.analyzer import analyze_text

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)

app = Flask(__name__, static_folder='static', template_folder='templates')
MODEL_NAME = "models/gemini-2.5-flash"

@app.route('/')
def home():
    return render_template('practice_arena.html')

@app.route('/chat', methods=['POST'])
def chat():
    data = request.get_json(force=True)
    user_message = data.get('message', '').strip()
    mode = data.get('mode', 'Confidence')

    if not user_message:
        return jsonify({'error': 'empty', 'message': 'Please type a message.'}), 400

    analysis = analyze_text(user_message)

    persona = {
        'Confidence': 'You are a concise motivational coach.',
        'Grammar': 'You are a polite grammar corrector.',
        'Empathy': 'You are an empathetic listener and guide.'
    }.get(mode, 'You are a concise motivational coach.')

    prompt = f"""{persona}
User message: {user_message}
NLP Analysis: Sentiment={analysis['sentiment']}; Emotion={analysis['emotion']}; Keywords={', '.join(analysis['keywords'])}
As the coach, reply helpfully and concisely. Include one actionable tip at the end.
"""

    try:
        model = genai.GenerativeModel(MODEL_NAME)
        response = model.generate_content(prompt)
        ai_text = getattr(response, 'text', None)
        if not ai_text and hasattr(response, 'candidates'):
            ai_text = response.candidates[0].content.parts[0].text

        return jsonify({'reply': ai_text, 'nlp': analysis})

    except Exception as e:
        print('Gemini error:', e)
        return jsonify({'error': 'exception', 'message': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
