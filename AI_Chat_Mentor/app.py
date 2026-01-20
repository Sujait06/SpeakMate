import os
from flask import Flask, request, jsonify, render_template
from google import genai
from google.genai import types
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Gemini API key
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env file.")

# Initialize Gemini client
try:
    client = genai.Client(api_key=GEMINI_API_KEY)
except Exception as e:
    print(f"Error initializing Gemini client: {e}")
    client = None

# Define coach personas
COACH_PERSONAS = {
    "Confidence": "You are the SpeakMate Confidence Coach. Respond encouragingly, focusing on public speaking and confidence.",
    "Grammar": "You are the SpeakMate Grammar Coach. Correct grammar politely and suggest improvements.",
    "Empathy": "You are the SpeakMate Empathy Coach. Help users express emotions and improve emotional intelligence."
}

@app.route('/')
def home():
    return render_template('practice_arena.html')

@app.route('/chat', methods=['POST'])
def chat():
    if not client:
        return jsonify({"error": "Gemini client not initialized."}), 500

    data = request.json
    user_message = data.get('message', '').strip()
    coach_mode = data.get('mode', 'Confidence')

    if not user_message:
        return jsonify({"response": "Please enter a message to start practicing."})

    system_instruction = COACH_PERSONAS.get(coach_mode, COACH_PERSONAS["Confidence"])

    config = types.GenerateContentConfig(
        system_instruction=system_instruction
    )

    try:
        response = client.models.generate_content(
            model='gemini-2.0-flash',
            contents=[user_message],
            config=config
        )
        return jsonify({"response": response.text})
    except Exception as e:
        print(f"Gemini API Error: {e}")
        return jsonify({"error": "AI communication failed."}), 500


if __name__ == '__main__':
    app.run(debug=True)
