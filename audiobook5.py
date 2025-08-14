"""
EchoVerse Audiobook v4 — Google TTS + IBM TTS (Multi-Language)
"""

import base64
import streamlit as st
from gtts import gTTS
import io
import os
from dotenv import load_dotenv
from ibm_watson import TextToSpeechV1
from ibm_cloud_sdk_core.authenticators import IAMAuthenticator

# --- Load .env and IBM credentials ---
load_dotenv()
IBM_API_KEY = os.getenv("Cn-hmHUsbvDH0m4qPhQP5bZFUqPt-0m1iDJXti_ACIDc")
IBM_TTS_URL = os.getenv("https://api.eu-de.text-to-speech.watson.cloud.ibm.com/instances/b034a647-bd01-4bee-b57f-5f4dae53564e")

# --- Setup IBM TTS client if creds available ---
ibm_tts = None
if IBM_API_KEY and IBM_TTS_URL:
    authenticator = IAMAuthenticator(IBM_API_KEY)
    ibm_tts = TextToSpeechV1(authenticator=authenticator)
    ibm_tts.set_service_url(IBM_TTS_URL)

# --- Helpers ---
def synthesize_gtts(text: str, lang: str = "en") -> bytes:
    """Google TTS: Convert text to speech."""
    tts = gTTS(text=text, lang=lang)
    buf = io.BytesIO()
    tts.write_to_fp(buf)
    return buf.getvalue()

def synthesize_ibm(text: str, voice: str) -> bytes:
    """IBM TTS: Convert text to speech."""
    if ibm_tts is None:
        st.error("IBM TTS not configured. Please add API key and URL in .env.")
        return b""
    response = ibm_tts.synthesize(
        text,
        voice=voice,
        accept="audio/mp3"
    ).get_result()
    return response.content

def download_button_bytes(data: bytes, filename: str, label: str):
    """Create a download link for audio."""
    b64 = base64.b64encode(data).decode()
    href = f'<a download="{filename}" href="data:audio/mpeg;base64,{b64}">{label}</a>'
    st.markdown(href, unsafe_allow_html=True)

# --- Streamlit UI ---
st.set_page_config(page_title="EchoVerse Audiobook v4", layout="wide")
st.title("📖 EchoVerse Audiobook v4 — Google + IBM TTS")

# --- File Upload ---
st.header("Upload Text File or Type Manually")
uploaded_file = st.file_uploader("Upload a .txt file", type=["txt"])
text_input = ""
if uploaded_file:
    text_input = uploaded_file.read().decode("utf-8")
    st.text_area("File Content Preview:", text_input, height=200)
else:
    text_input = st.text_area("Type text here:", "Chapter 1: Hello! Welcome to EchoVerse.", height=200)

# --- TTS Engine Selection ---
st.subheader("TTS Engine & Voice Selection")
engine = st.selectbox("Choose TTS Engine", ["Google TTS", "IBM TTS"])

if engine == "Google TTS":
    lang = st.selectbox("Select Language", [
        ("English", "en"),
        ("Hindi", "hi"),
        ("Kannada", "kn"),
        ("Telugu", "te"),
        ("Tamil", "ta")
    ], format_func=lambda x: x[0])[1]

elif engine == "IBM TTS":
    voice = st.selectbox("Select IBM Voice", [
        "en-US_AllisonV3Voice",
        "en-US_MichaelV3Voice",
        "hi-IN_AnanyaVoice",
        "kn-IN_SathvikVoice",
        "te-IN_SaiVoice",
        "ta-IN_VedhaVoice"
    ])

# --- Generate Audio ---
if st.button("🎵 Generate & Play Audio"):
    if not text_input.strip():
        st.warning("Please enter some text or upload a file first.")
    else:
        chapters = [line.strip() for line in text_input.split("\n") if line.strip()]
        for i, chapter in enumerate(chapters, start=1):
            st.subheader(f"Chapter {i}")
            if engine == "Google TTS":
                audio_bytes = synthesize_gtts(chapter, lang)
            else:
                audio_bytes = synthesize_ibm(chapter, voice)
            st.audio(audio_bytes, format="audio/mp3")
            download_button_bytes(audio_bytes, f"chapter_{i}.mp3", f"⬇️ Download Chapter {i}")
