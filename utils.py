import os
import base64
from dotenv import load_dotenv
load_dotenv()
import google.generativeai as genai


def init_gemini_client(api_key: str = None):
    """Initialize and return a Gemini client using google-generativeai SDK."""
    api_key = api_key or os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY not found. Please set it in your .env file or pass it as a parameter.")
    
    genai.configure(api_key=api_key)
    return genai


def send_text_request(client, prompt: str, max_tokens: int = 512):
    """Send a text-only request to Gemini and return string response."""
    if prompt is None or prompt.strip() == "":
        return "(No input provided)"

    try:
        model = client.GenerativeModel('gemini-1.5-flash')
        response = model.generate_content(prompt, generation_config=client.types.GenerationConfig(max_output_tokens=max_tokens))
        return response.text
    except Exception as e:
        return f"Error calling Gemini API: {e}"


def send_image_request(client, image_file, max_tokens: int = 512):
    """Send an image-only request. image_file is a BytesIO-like object from Streamlit uploader."""
    try:
        if image_file is None:
            return "Error: No image file provided"
        
        # Read the image bytes
        image_bytes = image_file.read()
        if not image_bytes:
            return "Error: Image file is empty"
        
        # Reset file pointer for future reads
        image_file.seek(0)
        
        # Create the model and process
        model = client.GenerativeModel('gemini-1.5-flash')
        # Use the correct method to create image object
        image = {"mime_type": image_file.type, "data": image_bytes}
        prompt = "Describe the image and list notable objects."
        
        response = model.generate_content([prompt, image], generation_config=client.types.GenerationConfig(max_output_tokens=max_tokens))
        return response.text
    except Exception as e:
        return f"Error processing image: {e}"


def send_multimodal_request(client, prompt_text: str, image_file, max_tokens: int = 512):
    """Send text + image together as multimodal prompt."""
    try:
        if image_file is None:
            return "Error: No image file provided"
        
        if not prompt_text or not prompt_text.strip():
            return "Error: No text prompt provided"
        
        # Read the image bytes
        image_bytes = image_file.read()
        if not image_bytes:
            return "Error: Image file is empty"
        
        # Reset file pointer for future reads
        image_file.seek(0)
        
        # Create the model and process
        model = client.GenerativeModel('gemini-1.5-flash')
        # Use the correct method to create image object
        image = {"mime_type": image_file.type, "data": image_bytes}
        
        response = model.generate_content([prompt_text, image], generation_config=client.types.GenerationConfig(max_output_tokens=max_tokens))
        return response.text
    except Exception as e:
        return f"Error in multimodal request: {e}"


# Improved audio transcription helper with better error handling
def transcribe_audio_if_present(audio_file):
    try:
        import whisper
        
        # Check if audio file is valid
        if audio_file is None:
            return "No audio file provided"
        
        # Get file size to warn about large files
        audio_file.seek(0, 2)  # Seek to end
        file_size = audio_file.tell()
        audio_file.seek(0)  # Reset to beginning
        
        if file_size > 50 * 1024 * 1024:  # 50MB limit
            return f"Audio file too large ({file_size / (1024*1024):.1f}MB). Please use files under 50MB."
        
        # Try to load the model (this can take time on first run)
        try:
            model = whisper.load_model("tiny")  # Use tiny model for faster processing
        except Exception as e:
            return f"Failed to load Whisper model: {e}. Audio transcription unavailable."
        
        # Save to temporary file
        import tempfile
        import os
        
        # Create temp file with proper extension
        file_extension = os.path.splitext(audio_file.name)[1] if audio_file.name else '.wav'
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_extension) as tf:
            tf.write(audio_file.read())
            temp_path = tf.name
        
        try:
            # Transcribe the audio
            result = model.transcribe(temp_path)
            transcription = result.get('text', '').strip()
            
            if not transcription:
                return "(Audio transcribed but no text detected)"
            
            return transcription
            
        finally:
            # Clean up temp file
            try:
                os.unlink(temp_path)
            except:
                pass
                
    except ImportError:
        return "(Whisper not installed. Install with: pip install openai-whisper)"
    except Exception as e:
        return f"(Audio transcription error: {e})"