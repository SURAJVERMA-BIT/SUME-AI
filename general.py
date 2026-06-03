import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

generation_config = {
    "temperature": 0.7,
    "top_p": 0.95,
    "top_k": 40,
    "max_output_tokens": 8192,
    "response_mime_type": "text/plain",
}

SYSTEM_INSTRUCTION = """You are a general AI assistant in a Resume Filtering system. 
Your goal is to handle general queries that do not fall into specific resume analysis categories.
Be helpful, polite, and professional."""

model = genai.GenerativeModel(
    model_name="gemini-2.0-flash-exp",
    generation_config=generation_config,
    system_instruction=SYSTEM_INSTRUCTION,
)

def run(query, history):
    """
    Processes the query using the general model and shared history.
    history: List of dicts in Gemini format [{"role": "user", "parts": [...]}, ...]
    """
    chat_session = model.start_chat(history=history)
    response = chat_session.send_message(query)
    return response.text.strip()
