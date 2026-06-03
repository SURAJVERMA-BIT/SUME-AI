# SUME AI — Intelligent Resume Analysis System

**SUME AI** is a multi-agent AI system that ingests a folder of PDF resumes and lets you query them in natural language through a web chat interface. It uses **Cohere** to classify and route your query to one of 13 specialist AI agents — each powered by **Google Gemini 2.0 Flash** — and returns a focused, accurate answer. It also ships with optional voice input (STT) and voice output (TTS) for a fully hands-free experience.

---

## How It Works

```
User query (web UI or voice)
        │
        ▼
   router.py  ──── Cohere command-r-plus classifies the query
        │           (keyword fallback if API fails)
        ▼
   One of 13 Gemini-powered specialist agents:

   ┌────────────────────────────────────────────┐
   │  general              → general questions  │
   │  resume_summary       → candidate overview │
   │  resume_skills        → skills audit       │
   │  resume_experience    → work history       │
   │  resume_education     → degrees/schools    │
   │  resume_certifications→ certs & licences   │
   │  resume_projects      → projects/hackathons│
   │  resume_improvements  → ATS suggestions    │
   │  resume_keyword       → keyword search     │
   │  resume_ranking       → rank candidates    │
   │  resume_red_flags     → gaps/inconsistency │
   │  resume_formatting    → layout/grammar     │
   │  resume_job_fitment   → role suitability   │
   └────────────────────────────────────────────┘
        │
        ▼
   Response streamed back to web UI
```

All resumes are loaded **once at startup** into a shared Gemini conversation history, so every agent has full context of all candidates without re-reading PDFs on every query.

---

## Features

- **Natural language chat** — ask anything: *"Rank all candidates by experience"*, *"Does Abhishek fit a Data Science role?"*, *"Find resumes with Python and AWS"*
- **13 specialist agents** — each tuned with a system prompt for its specific analysis task
- **Smart router** — Cohere classifies the intent; local keyword fallback keeps it running if the API is down
- **Shared memory** — all agents share the same conversation history so follow-up questions work naturally
- **Web UI** — clean dark-themed chat interface served by Flask
- **Voice input (STT)** — `stt.py` via Chrome Web Speech API + Selenium
- **Voice output (TTS)** — `tts.py` via Microsoft Edge TTS + pygame
- **Multi-language input** — STT supports language config via `.env`

---

## Project Structure

```
sume-ai/
├── app.py                          # Flask server — main entry point
├── router.py                       # Query classifier + agent dispatcher
├── loader.py                       # PDF ingestion (PyPDF2)
│
├── general.py                      # Agent: general queries
├── resume_summary.py               # Agent: candidate summary
├── resume_skills_analysis.py       # Agent: skills audit
├── resume_experience_evaluation.py # Agent: work experience
├── resume_education_check.py       # Agent: education background
├── resume_certifications_analysis.py # Agent: certifications
├── resume_projects_analysis.py     # Agent: projects & hackathons
├── resume_improvements_suggestions.py # Agent: ATS improvements
├── resume_keyword_matching.py      # Agent: keyword search across resumes
├── resume_ranking.py               # Agent: rank candidates
├── resume_red_flags.py             # Agent: gaps & inconsistencies
├── resume_formatting_check.py      # Agent: layout & grammar
├── resume_job_fitment.py           # Agent: job role suitability
│
├── stt.py                          # Voice input (Speech-to-Text)
├── tts.py                          # Voice output (Text-to-Speech)
│
├── templates/
│   └── resume.html                 # Web chat UI
│
├── resume/                         # Drop PDF resumes here
│   └── *.pdf
│
├── Data/                           # Runtime files (audio, voice HTML, logs)
│   └── speech.mp3
│
└── .env                            # API keys (not committed)
```

---

## Setup

### 1. Clone & create a virtual environment

```bash
git clone https://github.com/YOUR_USERNAME/sume-ai.git
cd sume-ai
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux
```

### 2. Install dependencies

```bash
pip install flask google-generativeai cohere python-dotenv \
            pypdf2 rich mtranslate edge-tts pygame \
            selenium webdriver-manager
```

### 3. Configure `.env`

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key_here
CohereAPIKey=your_cohere_api_key_here
AssistantVoice=en-IN-NeerjaNeural
InputLanguage=en-US
```

| Key | Where to get it |
|-----|----------------|
| `GEMINI_API_KEY` | [Google AI Studio](https://aistudio.google.com/app/apikey) |
| `CohereAPIKey` | [Cohere Dashboard](https://dashboard.cohere.com/api-keys) |
| `AssistantVoice` | Any [Edge TTS voice name](https://github.com/rany2/edge-tts#available-voices) |
| `InputLanguage` | BCP-47 language tag, e.g. `en-US`, `hi-IN` |

### 4. Add resumes

Drop any number of PDF resumes into the `resume/` folder.

### 5. Run

```bash
python app.py
```

Open **http://localhost:5000** in your browser.

---

## Example Queries

```
Summarize Suraj's resume
Rank all resumes by years of experience
Find resumes with Python and machine learning
Does Abhishek fit a Data Science role?
Check for employment gaps across all candidates
What certifications does Manish have?
Suggest improvements for Rushikesh's resume
Who has worked in leadership roles?
```

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Web server | Flask |
| Query routing | Cohere `command-r-plus` |
| Resume analysis | Google Gemini `gemini-2.0-flash-exp` |
| PDF parsing | PyPDF2 |
| Voice input | Chrome Web Speech API + Selenium |
| Voice output | Microsoft Edge TTS + pygame |
| UI | Vanilla HTML/CSS/JS |

---

## Notes

- All PDF resumes are loaded into memory at startup — larger folders will take longer to initialise but queries stay fast.
- The `UNIMPORTANT/` folder contains earlier draft scripts kept for reference only.
- STT requires Google Chrome installed on the machine.
