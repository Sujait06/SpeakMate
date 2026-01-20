from textblob import TextBlob
from nrclex import NRCLex
import re

def simple_keywords(text, top_n=3):
    words = re.findall(r"\w+", text.lower())
    stopwords = set(["the","is","in","and","to","a","of","it","i","you","my","me","for","on","that","this","with","as","are","was","be","at","by","an"])
    freqs = {}
    for w in words:
        if w in stopwords or len(w) < 3:
            continue
        freqs[w] = freqs.get(w,0)+1
    return [w for w,_ in sorted(freqs.items(), key=lambda x: x[1], reverse=True)[:top_n]]

def analyze_text(text):
    blob = TextBlob(text)
    polarity = blob.sentiment.polarity
    sentiment = 'Positive' if polarity > 0.2 else 'Negative' if polarity < -0.2 else 'Neutral'
    try:
        emo = NRCLex(text)
        emotions = emo.top_emotions
        emotion = emotions[0][0] if emotions else 'neutral'
    except Exception:
        emotion = 'neutral'
    keywords = simple_keywords(text, top_n=4)
    return {'sentiment': sentiment, 'polarity': polarity, 'emotion': emotion, 'keywords': keywords}
