import os, time
from flask import Flask, request, jsonify, render_template, redirect, url_for, session, send_from_directory
from dotenv import load_dotenv
import firebase_admin
from firebase_admin import credentials, auth as firebase_auth
import google.generativeai as genai
from textblob import TextBlob
from gtts import gTTS

load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET', 'speakmate_secret_key')

# Firebase admin key check
cred_path = os.path.join(os.path.dirname(__file__), 'firebase-admin-key.json')
if os.path.exists(cred_path):
    cred = credentials.Certificate(cred_path)
    firebase_admin.initialize_app(cred)
else:
    print('firebase-admin-key.json not found; Firebase admin features will not work until you add it.')

GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
else:
    print('GEMINI_API_KEY not set in .env; Gemini responses will be disabled.')

@app.route('/')
def home():
    if 'user' in session:
        return redirect(url_for('dashboard'))
    return render_template('auth.html')

@app.route('/auth')
def auth():
    return render_template('auth.html')

@app.route('/verify_token', methods=['POST'])
def verify_token():
    try:
        data = request.get_json()
        id_token = data.get('idToken')
        decoded = firebase_auth.verify_id_token(id_token)
        session['user'] = decoded.get('uid')
        session['user_email'] = decoded.get('email')
        return jsonify({'uid': decoded.get('uid'), 'email': decoded.get('email')})
    except Exception as e:
        return jsonify({'error': str(e)}), 401

@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect(url_for('auth'))
    return render_template('dashboard.html', user_email=session.get('user_email'))

@app.route('/practice_arena')
def practice_arena():
    if 'user' not in session:
        return redirect(url_for('auth'))
    return render_template('practice_arena.html', user_email=session.get('user_email'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('auth'))

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        message = data.get('message','').strip()
        if not message:
            return jsonify({'response':'Please type something to begin.'})

        polarity = TextBlob(message).sentiment.polarity
        tone = 'positive' if polarity>0.3 else 'negative' if polarity<-0.3 else 'neutral'
        ai_text = "I'm here to help you practice."

        if GEMINI_API_KEY:
            try:
                model = genai.GenerativeModel('models/gemini-2.5-flash')
                prompt = f'You are SpeakMate, an empathetic coaching assistant. The user said: \"{message}\". Respond concisely, friendly, and give tips.'
                response = model.generate_content(prompt)
                ai_text = getattr(response, 'text', ai_text)
            except Exception as e:
                print('Gemini error:', e)

        tts_url = None
        try:
            tts = gTTS(ai_text, lang='en')
            fname = f'tts_{int(time.time()*1000)}.mp3'
            out_path = os.path.join('static', fname)
            tts.save(out_path)
            tts_url = '/' + out_path.replace('\\','/')
        except Exception as e:
            print('TTS error:', e)

        return jsonify({'response': ai_text, 'tone': tone, 'tts': tts_url})
    except Exception as e:
        print('Chat route error:', e)
        return jsonify({'error': str(e)}), 500

@app.route('/static/<path:filename>')
def static_files(filename):
    return send_from_directory('static', filename)

if __name__ == '__main__':
    app.run(debug=True)
