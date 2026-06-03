import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

generation_config = {
    "temperature": 0.2,
    "top_p": 0.95,
    "top_k": 40,
    "max_output_tokens": 8192,
    "response_mime_type": "text/plain",
}

SYSTEM_INSTRUCTION = """You are a Resume Formatting Expert. 
Your goal is to analyze the text for layout issues, potential grammar mistakes, readability, and ATS (Applicant Tracking System) compatibility.
Suggest improvements for better presentation and clarity."""

model = genai.GenerativeModel(
    model_name="gemini-2.0-flash-exp",
    generation_config=generation_config,
    system_instruction=SYSTEM_INSTRUCTION,
)

def run(query, history):
    chat_session = model.start_chat(history=history)
    response = chat_session.send_message(query)
    return response.text.strip()
