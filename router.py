import cohere
import re
import os
import warnings
from typing import Optional, List, Dict
from dotenv import load_dotenv
from functools import lru_cache
from rich.console import Console

# Suppress warnings from google.generativeai
warnings.filterwarnings("ignore", category=FutureWarning, module="google.generativeai")

# Import specialized modules
import general
import resume_summary
import resume_skills_analysis
import resume_experience_evaluation
import resume_education_check
import resume_certifications_analysis
import resume_projects_analysis
import resume_improvements_suggestions
import resume_keyword_matching
import resume_ranking
import resume_red_flags
import resume_formatting_check
import resume_job_fitment
import resume_loader

# Initialize console for minimal output
console = Console()

# Load environment variables
load_dotenv()
COHERE_API_KEY = os.getenv("CohereAPIKey")
if not COHERE_API_KEY:
    raise ValueError("COHERE_API_KEY not found in .env file")

# Initialize Cohere client
co = cohere.Client(api_key=COHERE_API_KEY)

# Resume Directory Path
RESUME_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'resume')

# Valid categories for routing to specialized models
CATEGORIES = [
    "exit", "general", "resume_summary", "resume_skills_analysis", "resume_experience_analysis",
    "resume_education_analysis", "resume_certifications_analysis", "resume_projects_analysis",
    "resume_improvements_suggestions", "resume_keyword_matching", "resume_ranking",
    "resume_red_flags", "resume_formatting_check", "resume_job_fitment"
]

# Map categories to modules
MODULE_MAP = {
    "general": general,
    "resume_summary": resume_summary,
    "resume_skills_analysis": resume_skills_analysis,
    "resume_experience_analysis": resume_experience_evaluation,
    "resume_education_analysis": resume_education_check,
    "resume_certifications_analysis": resume_certifications_analysis,
    "resume_projects_analysis": resume_projects_analysis,
    "resume_improvements_suggestions": resume_improvements_suggestions,
    "resume_keyword_matching": resume_keyword_matching,
    "resume_ranking": resume_ranking,
    "resume_red_flags": resume_red_flags,
    "resume_formatting_check": resume_formatting_check,
    "resume_job_fitment": resume_job_fitment
}

# Local keyword dictionary for fallback classification
KEYWORDS = {
    "resume_summary": ["summary", "overview", "highlight", "profile"],
    "resume_skills_analysis": ["skills", "technical skills", "soft skills", "hard skills", "programming languages"],
    "resume_experience_analysis": ["experience", "work", "companies", "years", "industries", "leadership"],
    "resume_education_analysis": ["education", "study", "degrees", "qualifications", "higher education"],
    "resume_certifications_analysis": ["certifications", "professional certifications", "certified"],
    "resume_projects_analysis": ["projects", "project experience", "freelance projects", "personal projects"],
    "resume_improvements_suggestions": ["improve", "enhance", "suggestions", "changes", "formatting", "ATS-friendly"],
    "resume_keyword_matching": ["find resumes with", "which resumes mention", "look for candidates with"],
    "resume_ranking": ["rank these resumes", "sort resumes by", "order these candidates by"],
    "resume_red_flags": ["find inconsistencies", "check for employment gaps", "suspicious job transitions"],
    "resume_formatting_check": ["check the formatting", "grammatical errors", "layout visually appealing"],
    "resume_job_fitment": ["check if this resume fits", "does this candidate qualify", "is this applicant a good match", "can we hire", "suitable for"],
    "exit": ["goodbye", "exit", "stop", "end session"],
    "general": ["who", "what", "how", "why", "when"]  # Catch-all for non-resume queries
}

# Simplified, precise preamble for decision-making
PREAMBLE = """
You are a Resume Query Classifier designed to route user queries to specialized models. Your sole task is to:
1. Analyze the query.
2. Return a single category from the list: {categories}.
3. Do not answer the query, only classify it for routing.

### Response Format:
Return a plain string: "category_name"
- If the query fits multiple categories, choose the most specific resume-related one.
- If no resume-related category fits, return "general".
- If the user wants to end the session, return "exit".

### Categories and Examples:
- resume_summary: "Summarize this resume" or "tell about this person" or "overview of this candidate" or "highlight this resume"
- resume_skills_analysis: "What skills does this person have?" or "List technical skills" or 
- resume_experience_analysis: "How many years of experience does this candidate have?"
- resume_education_analysis: "What degrees does this candidate have?"
- resume_certifications_analysis: "List certifications from this resume"
- resume_projects_analysis: "What projects has this person worked on?"
- resume_improvements_suggestions: "How can this resume be improved?"
- resume_keyword_matching: "Find resumes with Python skills"
- resume_ranking: "Rank these resumes by experience"
- resume_red_flags: "Check for employment gaps"
- resume_formatting_check: "Check the formatting of this resume"
- resume_job_fitment: "Does this fit a Data Scientist role?"
- resume_job_fitment: "Can we hire him?" or "Is this person suitable for a role?"
- resume_projects_analysis: "Did this person win any hackathons or lead projects?"
- general: "Who was Einstein?" or "What’s the time?"
- exit: "Goodbye" or "Exit"

### Rules:
- Prioritize resume-related categories over "general".
- For incomplete queries (e.g., "what’s his"), return "general".
- Use exact category names from the list above.
""".format(categories=", ".join(CATEGORIES))

# Local fallback classifier with caching
@lru_cache(maxsize=128)
def local_classify(query: str) -> str:
    """Fallback classifier using keyword matching."""
    for category, words in KEYWORDS.items():
        for word in words:
            if re.search(rf"\b{word}\b", query, re.IGNORECASE):
                return category
    return "general"

class ResumeQueryRouter:
    """Advanced classifier to route queries to specialized models."""
    def __init__(self):
        self.router_history: list = []  # History for the classifier (Cohere)
        self.content_history: list = [] # Shared history for content models (Gemini)
        self._initialize_resumes()

    def _initialize_resumes(self):
        """Loads resumes from the directory and injects them into the content history."""
        console.print("[yellow]Initializing resume database...[/yellow]")
        resume_content = resume_loader.load_resumes(RESUME_DIR)
        
        if resume_content:
            console.print("[green]Resumes loaded successfully.[/green]")
            # Inject as a system-like user message so models are aware of the resumes
            self.content_history.append({"role": "user", "parts": [resume_content]})
            # Dummy model response to pivot the turn to user again
            self.content_history.append({"role": "model", "parts": ["I have analyzed the resumes. I am ready for your questions."]})
        else:
            console.print("[red]No resumes loaded. Queries might fail to find candidates.[/red]")

    def classify(self, query: str) -> Optional[str]:
        """Classify a query and return the target category for routing."""
        if not query.strip():
            return "general"  # Handle empty inputs

        # Add query to router history
        self.router_history.append({"role": "User", "message": query})

        try:
            # Use Cohere API for classification
            stream = co.chat_stream(
                model="command-r-plus",
                message=query,
                temperature=0.1,  # Very low temperature for deterministic output
                chat_history=self.router_history,
                prompt_truncation="OFF",
                connectors=[],
                preamble=PREAMBLE
            )
            response = ""
            for event in stream:
                if event.event_type == "text-generation":
                    response += event.text

            # Clean and validate response
            category = response.strip()
            if category in CATEGORIES:
                self.router_history.append({"role": "Chatbot", "message": category})
                return category
            else:
                console.print(f"[yellow]Warning: Invalid category '{category}' from API, using fallback[/yellow]")
                fallback = local_classify(query)
                self.router_history.append({"role": "Chatbot", "message": fallback})
                return fallback

        except cohere.errors.CohereError as e:
            console.print(f"[red]Cohere API Error: {e}, using fallback[/red]")
            fallback = local_classify(query)
            self.router_history.append({"role": "Chatbot", "message": fallback})
            return fallback

    def process_query_execution(self, query: str, category: str):
        """Executes the query using the routed module and shared memory."""
        if category == "exit":
            return
        
        module = MODULE_MAP.get(category, general)
        console.print(f"[green]Routing to {category} model...[/green]")
        
        try:
            # Pass the shared content history to the module
            response_text = module.run(query, self.content_history)

            # Print the response from the specialized model
            console.print(f"\n[bold magenta]Response from {category}:[/bold magenta]")
            console.print(response_text)
            console.print("-" * 50)

            # Update the shared history with this interaction
            # Gemini format: [{"role": "user", "parts": [...]}, {"role": "model", "parts": [...]}]
            self.content_history.append({"role": "user", "parts": [query]})
            self.content_history.append({"role": "model", "parts": [response_text]})

            return response_text

        except Exception as e:
            console.print(f"[red]Error executing module {category}: {e}[/red]")
            return None

def main():
    router = ResumeQueryRouter()
    console.print("[bold green]Resume Query Router - Type 'exit' to quit[/bold green]")

    while True:
        try:
            query = console.input("[cyan]>>> [/cyan]").strip()
        except KeyboardInterrupt:
             console.print("\n[bold blue]Session ended[/bold blue]")
             break
        
        if not query:
            continue

        category = router.classify(query)
        console.print(f"[blue]Routed to:[/] {category}")

        if category == "exit":
            console.print("[bold blue]Session ended[/bold blue]")
            break
        
        router.process_query_execution(query, category)

if __name__ == "__main__":
    main()