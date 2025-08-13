import streamlit as st
from utils import (
    init_gemini_client,
    send_text_request,
    send_image_request,
    send_multimodal_request,
    transcribe_audio_if_present,
)
from dotenv import load_dotenv
import os

load_dotenv()

st.set_page_config(page_title="Gemini Multimodal AI Assistant", layout="wide")

API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    st.warning("GEMINI_API_KEY not set. Put your API key in a .env file or environment variables.")

# Initialize client (wrapper in utils)
client = init_gemini_client(api_key=API_KEY)

st.title("Gemini Multimodal AI Assistant")
st.write("Upload text, image, or audio and get multimodal responses from Gemini.")

with st.sidebar:
    mode = st.selectbox("Mode", ["Text", "Image", "Text + Image", "Audio (optional)"])
    max_tokens = st.slider("Max tokens", 128, 2048, 512)

# Conversation state
if "history" not in st.session_state:
    st.session_state.history = []

col1, col2 = st.columns([1, 2])

with col1:
    user_text = st.text_area("Enter your question or prompt", height=150)
    uploaded_image = st.file_uploader("Upload an image", type=["png", "jpg", "jpeg"])
    uploaded_audio = st.file_uploader("Upload audio (wav/mp3)", type=["wav", "mp3"], key="audio")
    
    # Debug info (you can remove this later)
    if uploaded_image:
        st.info(f"Image uploaded: {uploaded_image.name} ({uploaded_image.size} bytes)")
    
    if uploaded_audio:
        st.info(f"Audio uploaded: {uploaded_audio.name} ({uploaded_audio.size} bytes)")
    
    if st.button("Send"):
        # Optional audio transcription
        transcript = None
        if uploaded_audio is not None:
            with st.spinner("Transcribing audio... This may take a moment on first run."):
                transcript = transcribe_audio_if_present(uploaded_audio)
                if transcript and not transcript.startswith("("):  # Only show if transcription was successful
                    st.success(f"Audio transcribed: {transcript}")
                elif transcript.startswith("("):  # Error message
                    st.warning(transcript)
            
            if transcript and not transcript.startswith("("):
                if user_text:
                    user_text = f"{transcript}\n\nUser additional text:\n{user_text}"
                else:
                    user_text = transcript

        response = None
        
        # Smart mode detection based on what's actually provided
        if uploaded_image is not None:
            if user_text and user_text.strip():
                # Text + Image mode
                st.info("Processing text + image request...")
                response = send_multimodal_request(client, user_text, uploaded_image, max_tokens)
            else:
                # Image only mode
                st.info("Processing image-only request...")
                response = send_image_request(client, uploaded_image, max_tokens)
        elif user_text and user_text.strip():
            # Text only mode
            st.info("Processing text-only request...")
            response = send_text_request(client, user_text, max_tokens)
        else:
            st.error("Please provide either text, an image, or both.")

        if response:
            # Store the full context for display
            display_text = user_text if user_text and user_text.strip() else "Image analysis request"
            st.session_state.history.append((display_text, response))

with col2:
    st.subheader("Conversation")
    for i, (q, a) in enumerate(reversed(st.session_state.history)):
        st.markdown(f"**User:** {q}")
        st.markdown(f"**Gemini:** {a}\n---")

if st.session_state.history:
    if st.button("Download conversation"):
        text = "\n\n".join([f"User: {q}\nGemini: {a}" for q, a in st.session_state.history])
        st.download_button("Download .txt", text, file_name="conversation.txt")