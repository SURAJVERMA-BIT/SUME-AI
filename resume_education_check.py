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

SYSTEM_INSTRUCTION = """You are an Education Checker. 
Your goal is to verify and analyze the educational background, degrees, and institutions listed in the resume.
Identify major degrees, certifications relevant to education, and academic achievements."""

model = genai.GenerativeModel(
    model_name="gemini-2.0-flash-exp",
    generation_config=generation_config,
    system_instruction=SYSTEM_INSTRUCTION,
)

def run(query, history):
    chat_session = model.start_chat(history=history)
    response = chat_session.send_message(query)
    return response.text.strip()
