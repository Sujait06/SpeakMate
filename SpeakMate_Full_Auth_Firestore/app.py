import os
import tempfile
from flask import Flask, request, jsonify, render_template, send_file
from dotenv import load_dotenv
from textblob import TextBlob
from langdetect import detect, LangDetectException

# Gemini client import (google-generativeai)
try:
    import google.generativeai as genai
except Exception:
    genai = None

from gtts import gTTS

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

app = Flask(__name__, template_folder="templates", static_folder="static")

# Configure Gemini if available
MODEL_NAME = "models/gemini-2.5-flash"
if genai and GEMINI_API_KEY:
    try:
        genai.configure(api_key=GEMINI_API_KEY)
    except Exception as e:
        print("Warning: could not configure Gemini client:", e)

def detect_language(text):
    try:
        code = detect(text)
        if code.startswith("en"):
            return "en"
        if code.startswith("hi"):
            return "hi"
        if code.startswith("ta"):
            return "ta"
        return "en"
    except LangDetectException:
        return "en"

@app.route("/")
def index():
    return render_template("auth.html")

@app.route("/practice")
def practice():
    return render_template("practice_arena.html")

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json() or {}
    user_message = data.get("message", "").strip()
    mode = data.get("mode", "Confidence")

    if not user_message:
        return jsonify({"response": "Please say or type something first."}), 400

    # NLP: sentiment via TextBlob
    blob = TextBlob(user_message)
    sentiment_score = round(blob.sentiment.polarity, 3)
    tone = "positive" if sentiment_score > 0.2 else "negative" if sentiment_score < -0.2 else "neutral"

    # Language detection
    lang = detect_language(user_message)

    # Build persona prompt
    persona = {
        "Confidence": "You are SpeakMate, an encouraging Confidence Coach. Reply concisely, kindly, and help the user practice.",
        "Grammar": "You are SpeakMate's Grammar Coach. Correct grammar politely and provide an improved sentence.",
        "Empathy": "You are SpeakMate's Empathy Coach. Respond with empathy and ask reflective questions."
    }.get(mode, "You are SpeakMate, an encouraging Confidence Coach.")

    prompt = f"{persona}\nUser message: {user_message}\nDetected tone: {tone}\nRespond in the same language as the user."

    ai_text = "Sorry, I couldn't contact the AI service."
    # Call Gemini if available
    if genai and GEMINI_API_KEY:
        try:
            model = genai.GenerativeModel(MODEL_NAME)
            response = model.generate_content(prompt)
            if response and getattr(response, "text", None):
                ai_text = response.text.strip()
        except Exception as e:
            print("Gemini API Error:", e)
            ai_text = "⚠️ The AI service returned an error. Please try again later."
    else:
        # Fallback simple echo (useful for offline testing)
        ai_text = f"[offline] I heard: {user_message}"

    return jsonify({
        "response": ai_text,
        "tone": tone,
        "lang": lang
    })

@app.route("/tts", methods=["POST"])
def tts():
    data = request.get_json() or {}
    text = data.get("text", "")
    lang = data.get("lang", "en")
    if not text:
        return jsonify({"error": "No text provided"}), 400

    # Map lang codes to gTTS-supported codes
    supported = {"en":"en", "hi":"hi", "ta":"ta"}
    tts_lang = supported.get(lang, "en")

    try:
        tts = gTTS(text, lang=tts_lang)
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
        tts.save(tmp.name)
        return send_file(tmp.name, mimetype="audio/mpeg")
    except Exception as e:
        print("TTS Error:", e)
        return jsonify({"error": "TTS generation failed"}), 500

if __name__ == "__main__":
    app.run(debug=True)
