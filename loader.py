import os
from pypdf import PdfReader
from rich.console import Console

console = Console()

def load_resumes(resume_directory: str) -> str:
    """
    Reads all PDF files from the specified directory and returns their content as a single string.
    """
    if not os.path.exists(resume_directory):
        console.print(f"[red]Resume directory not found: {resume_directory}[/red]")
        return ""

    all_resumes_text = "Here are the resumes to analyze:\n\n"
    pdf_files = [f for f in os.listdir(resume_directory) if f.lower().endswith('.pdf')]

    if not pdf_files:
        console.print(f"[yellow]No PDF files found in {resume_directory}[/yellow]")
        return ""

    console.print(f"[green]Found {len(pdf_files)} resumes. Loading...[/green]")

    for filename in pdf_files:
        file_path = os.path.join(resume_directory, filename)
        try:
            reader = PdfReader(file_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            
            all_resumes_text += f"--- START OF RESUME: {filename} ---\n"
            all_resumes_text += text
            all_resumes_text += f"\n--- END OF RESUME: {filename} ---\n\n"
            console.print(f"[blue]Loaded: {filename}[/blue]")
        except Exception as e:
            console.print(f"[red]Error loading {filename}: {e}[/red]")

    return all_resumes_text
