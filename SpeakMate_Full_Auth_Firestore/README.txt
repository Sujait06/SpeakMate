SpeakMate Full - Auth + Firestore + Gemini + NLP + Voice
=======================================================

Setup (Windows)
---------------

1. Create a Python virtual environment (recommended)
   python -m venv venv
   venv\Scripts\activate

2. Install dependencies
   pip install -r requirements.txt

3. Edit the .env file and add your Gemini API key:
   GEMINI_API_KEY=YOUR_REAL_GEMINI_API_KEY

4. Run the app
   python app.py

5. Open browser:
   http://127.0.0.1:5000

Notes
-----
- Firebase config for your project is already included in static/firebase-init.js
- Chat saving to Firestore is performed from the frontend (if user signs in)
- If you don't have a Gemini API key or google-generativeai installed, the app will run in offline demo mode (AI echoes input)
