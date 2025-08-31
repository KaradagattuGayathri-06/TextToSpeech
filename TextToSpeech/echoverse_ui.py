# echoverse_ui.py

import streamlit as st
from gtts import gTTS
import os
import json
from io import BytesIO

# --- Session file ---
SESSION_FILE = "session_log.json"

# --- Tone rewriting (mocked) ---
def rewrite_text(text, tone):
    tone_prefix = {
        "Neutral": "",
        "Suspenseful": "With a looming sense of tension, ",
        "Inspiring": "With uplifting and motivational language, "
    }
    return f"{tone_prefix.get(tone, '')}{text.strip()}"

# --- Voice synthesis ---
def synthesize_voice(text):
    tts = gTTS(text=text, lang='en')
    audio_io = BytesIO()
    tts.write_to_fp(audio_io)
    audio_io.seek(0)
    return audio_io

# --- Save session metadata ---
def save_session(meta):
    if os.path.exists(SESSION_FILE):
        with open(SESSION_FILE, "r") as f:
            sessions = json.load(f)
    else:
        sessions = []
    sessions.append(meta)
    with open(SESSION_FILE, "w") as f:
        json.dump(sessions, f, indent=2)

# --- Streamlit UI ---
def main():
    st.set_page_config(page_title="EchoVerse – AI Audiobook Creator", layout="wide")
    st.title("🎧 EchoVerse – AI-Powered Audiobook Creator")

    # Sidebar inputs
    st.sidebar.header("🎚️ Controls")
    input_mode = st.sidebar.radio("Input Mode", ["Type Text", "Upload .txt File"])
    tone = st.sidebar.selectbox("Select Tone", ["Neutral", "Suspenseful", "Inspiring"])
    voice = st.sidebar.selectbox("Select Voice", ["Lisa", "Michael", "Allison", "Kate"])

    # Text input
    if input_mode == "Type Text":
        user_text = st.text_area("📜 Enter your story/text here:", height=200)
    else:
        uploaded_file = st.file_uploader("📁 Upload a .txt file (max 200MB):", type=["txt"])
        user_text = ""
        if uploaded_file:
            if uploaded_file.size < 200 * 1024 * 1024:
                user_text = uploaded_file.read().decode("utf-8")
            else:
                st.error("File size exceeds 200MB limit.")

    if user_text:
        if st.button("✨ Generate Audiobook"):
            rewritten_text = rewrite_text(user_text, tone)
            audio = synthesize_voice(rewritten_text)

            col1, col2 = st.columns(2)
            with col1:
                st.subheader("📝 Original Text")
                st.write(user_text)
            with col2:
                st.subheader("🪄 Rewritten Text")
                st.write(rewritten_text)

            st.subheader("🔊 Audio Playback")
            st.audio(audio, format='audio/mp3')

            st.download_button("📥 Download MP3", data=audio, file_name=f"{voice}_{tone}.mp3", mime="audio/mp3")

            # Save session metadata
            session_data = {
                "tone": tone,
                "voice": voice,
                "original_text": user_text[:300],
                "rewritten_text": rewritten_text[:300],
                "audio_file": f"{voice}_{tone}.mp3"
            }
            save_session(session_data)
            st.success("✅ Session saved and audio generated!")

if __name__ == "__main__":
    main()