from fastapi import FastAPI
from pydantic import BaseModel
import openai  # Make sure to run 'pip install openai'
import os
from dotenv import load_dotenv
load_dotenv()

from app.github import clone_repo
from app.parser import parse_repo_structure, read_file_content # Added read_file_content

app = FastAPI()

class RepoRequest(BaseModel):
    repo_url: str

# --- NEW: Added for Step 12 ---
class ExplainRequest(BaseModel):
    file_path: str
# ------------------------------

@app.get("/")
def home():
    return {"message": "CodeLens AI API running"}

@app.post("/import-repo")
def import_repo(data: RepoRequest):
    repo = clone_repo(data.repo_url)
    structure = parse_repo_structure(repo["path"])
    
    # NEW: Index the files for chat
    index_repo(repo["repo_id"], structure)

    return {
        "repo_id": repo["repo_id"],
        "files": structure[:50]
    }

# --- NEW: Added for Step 12 ---
@app.post("/explain")
def explain_code(data: ExplainRequest):
    # 1. Read the file content using the function you added to parser.py
    code_content = read_file_content(data.file_path)
    
    # 2. Check if the file was read successfully
    if code_content.startswith("Error reading file"):
        return {"error": code_content}

    # 3. Call OpenAI (Replace with your actual API key)
    # Hint: You can get one at platform.openai.com
    client = openai.OpenAI(api_key="YOUR_OPENAI_API_KEY_HERE")
    
    response = client.chat.completions.create(
        model="gpt-4o", # or "gpt-3.5-turbo"
        messages=[
            {"role": "system", "content": "You are a helpful AI that explains code simply."},
            {"role": "user", "content": f"Explain this code:\n\n{code_content}"}
        ]
    )
    
    return {"explanation": response.choices[0].message.content}
# ------------------------------
from app.vector_store import index_repo, query_repo

class ChatRequest(BaseModel):
    repo_id: str
    question: str

@app.post("/chat")
def chat_with_repo(data: ChatRequest):
    # 1. Search ChromaDB for relevant code
    context_code = query_repo(data.repo_id, data.question)
    
    # 2. Send the code + the question to OpenAI
    client = openai.OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
    
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": "You are a senior dev. Use the provided code snippets to answer the user's question about the codebase."},
            {"role": "user", "content": f"Context code:\n{context_code}\n\nQuestion: {data.question}"}
        ]
    )
    
    return {"answer": response.choices[0].message.content}