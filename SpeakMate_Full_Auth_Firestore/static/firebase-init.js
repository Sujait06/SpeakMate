// Firebase SDK imports (modular)
import { initializeApp } from "https://www.gstatic.com/firebasejs/10.12.0/firebase-app.js";
import { getAuth, signInWithPopup, GoogleAuthProvider, signOut } from "https://www.gstatic.com/firebasejs/10.12.0/firebase-auth.js";
import { getFirestore, collection, addDoc } from "https://www.gstatic.com/firebasejs/10.12.0/firebase-firestore.js";

// Firebase Config (speakmate-bbd0d)
const firebaseConfig = {
  apiKey: "AIzaSyAS742ShnZCHr-WogaLPW5LRoXoKywhlqI",
  authDomain: "speakmate-bbd0d.firebaseapp.com",
  projectId: "speakmate-bbd0d",
  storageBucket: "speakmate-bbd0d.firebasestorage.app",
  messagingSenderId: "505041873796",
  appId: "1:505041873796:web:3c37a86c784c7e626ecbd1",
  measurementId: "G-V9XPKTQ7D4"
};

const app = initializeApp(firebaseConfig);
export const auth = getAuth(app);
export const provider = new GoogleAuthProvider();
export const db = getFirestore(app);

// Google sign-in helper (used in auth.html)
export async function signInWithGoogle() {
  try {
    const result = await signInWithPopup(auth, provider);
    localStorage.setItem("speakmate_user", JSON.stringify({
      uid: result.user.uid,
      displayName: result.user.displayName,
      email: result.user.email,
      photoURL: result.user.photoURL
    }));
    window.location.href = "/practice";
  } catch (err) {
    alert("Google sign-in error: " + err.message);
  }
}

// Sign-out helper
export async function signOutUser() {
  try {
    await signOut(auth);
    localStorage.removeItem("speakmate_user");
    window.location.href = "/";
  } catch (err) {
    console.error(err);
  }
}

// Save chat to Firestore (frontend-side)
export async function saveChat(userId, userMessage, aiResponse, lang, mode="Confidence") {
  try {
    const chatsRef = collection(db, "users", userId, "chats");
    await addDoc(chatsRef, {
      userMessage,
      aiResponse,
      lang,
      mode,
      timestamp: new Date().toISOString()
    });
  } catch (e) {
    console.error("Firestore save error:", e);
  }
}
