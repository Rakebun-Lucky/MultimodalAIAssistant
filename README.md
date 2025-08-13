# Gemini Multimodal AI Assistant

**A professional multimodal AI assistant** built with **Streamlit** and the **Google Gemini API** (free tier). The app accepts text, images and optional audio (via local transcription) and returns context-aware responses using Gemini's multimodal capabilities. Perfect for showcasing on GitHub and Upwork.

## Features
- Text chat with context
- Image understanding & Visual Q&A
- Text + Image hybrid prompts
- Optional audio upload (transcribed locally) before sending to Gemini
- Download conversation as `.txt`

## Tech Stack
- Streamlit (UI)
- Google GenAI / Gemini API (multimodal)
- Python 3.9+
- Pillow, OpenCV for image handling
- Whisper (optional) for audio transcription

## Quickstart

### 1. Clone the repo
```bash
git clone <your-repo-url>
cd MultimodalAIAssistant
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Get your Gemini API key
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the generated API key

### 4. Create environment file
Create a `.env` file in the project root:
```bash
echo "GEMINI_API_KEY=your_actual_api_key_here" > .env
```
**Replace `your_actual_api_key_here` with the API key you copied in step 3.**

### 5. Run the app
```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## Usage
- **Text Mode**: Chat with text only
- **Image Mode**: Upload an image and get AI analysis
- **Text + Image**: Combine text prompts with image uploads
- **Audio (optional)**: Upload audio files for transcription before sending to Gemini

## Troubleshooting
- **"GEMINI_API_KEY not set"**: Make sure you created a `.env` file with your API key
- **"Google GenAI SDK not installed"**: Run `pip install -r requirements.txt`
- **API errors**: Check that your API key is valid and has sufficient quota
