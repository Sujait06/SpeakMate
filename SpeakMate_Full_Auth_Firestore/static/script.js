import { signInWithGoogle, signOutUser, saveChat } from "./firebase-init.js";

const user = JSON.parse(localStorage.getItem("speakmate_user") || "null");
if (!user && window.location.pathname !== "/"):
    // If not logged in and not on auth page, redirect
    window.location.href = "/";

const chatWindow = document.getElementById("chat-window");
const input = document.getElementById("userInput");
const sendBtn = document.getElementById("sendBtn");
const micBtn = document.getElementById("micBtn");
const stopBtn = document.getElementById("stopBtn");
let isRecording = false;
let isSpeaking = false;
let currentAudio = null;
let recognition = null;

// Helpers
function appendMessage(role, text) {
  const div = document.createElement("div");
  div.className = `p-3 rounded-xl max-w-[80%] ${role === "user" ? "ml-auto bg-blue-600 text-white" : "bg-gray-100 text-gray-800"}`;
  div.textContent = text;
  chatWindow.appendChild(div);
  chatWindow.scrollTop = chatWindow.scrollHeight;
}

async function sendMessage() {
  if (isSpeaking) return;
  const msg = input.value.trim();
  if (!msg) return;
  appendMessage("user", msg);
  input.value = "";
  appendMessage("bot", "💭 Thinking...");

  try {
    const res = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: msg, mode: "Confidence" })
    });
    const data = await res.json();
    // remove thinking bubble
    chatWindow.removeChild(chatWindow.lastChild);
    appendMessage("bot", data.response || "⚠️ No response");
    // TTS
    isSpeaking = true;
    const ttsRes = await fetch("/tts", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: data.response, lang: data.lang })
    });
    const blob = await ttsRes.blob();
    const url = URL.createObjectURL(blob);
    if (currentAudio) {
      try { currentAudio.pause(); } catch(e){}
    }
    currentAudio = new Audio(url);
    currentAudio.play();
    currentAudio.onended = () => { isSpeaking = false; };
    // Save chat to Firestore if user exists
    const u = JSON.parse(localStorage.getItem("speakmate_user") || "null");
    if (u) {
      saveChat(u.uid, msg, data.response, data.lang, "Confidence");
    }
  } catch (e) {
    console.error(e);
    appendMessage("bot", "⚠️ Server error");
  }
}

sendBtn?.addEventListener("click", sendMessage);
input?.addEventListener("keypress", (e)=>{ if (e.key === "Enter") sendMessage(); });

// Mic setup (Web Speech API)
function setupRecognition() {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRecognition) {
    alert("Speech recognition not supported in this browser.");
    return;
  }
  recognition = new SpeechRecognition();
  recognition.lang = "en-US";
  recognition.interimResults = false;
  recognition.continuous = false;
  recognition.onstart = () => { isRecording = true; micBtn.textContent = "⏹️"; };
  recognition.onend = () => { isRecording = false; micBtn.textContent = "🎙️"; };
  recognition.onresult = (e) => {
    const text = e.results[0][0].transcript;
    input.value = text;
    sendMessage();
  };
}

micBtn?.addEventListener("click", ()=>{
  if (isSpeaking) return;
  if (!isRecording) {
    if (!recognition) setupRecognition();
    recognition.start();
  } else {
    recognition.stop();
  }
});

// Stop button to halt current audio
stopBtn?.addEventListener("click", ()=>{
  if (currentAudio) {
    try { currentAudio.pause(); currentAudio.currentTime = 0; } catch(e){}
    isSpeaking = false;
  }
});

// Auth page binding
const googleBtn = document.getElementById("googleSignInBtn");
if (googleBtn) googleBtn.addEventListener("click", signInWithGoogle);

const logoutBtn = document.getElementById("logoutBtn");
if (logoutBtn) logoutBtn.addEventListener("click", signOutUser);
