import chromadb
from chromadb.utils import embedding_functions
import os
# Move this import to the top to fix the "read_file_content is not defined" error
from app.parser import read_file_content 

# 1. Initialize the Chroma Client
client = chromadb.PersistentClient(path="./chroma_db")

# 2. Use OpenAI's embedding model
openai_ef = embedding_functions.OpenAIEmbeddingFunction(
    api_key=os.environ.get("OPENAI_API_KEY"),
    model_name="text-embedding-3-small"
)

def index_repo(repo_id: str, files: list):
    """
    Takes the file list, reads content, and saves to ChromaDB.
    """
    # Fix the naming convention to be consistent
    collection_name = f"repo_{repo_id.replace('-', '_')}"
    
    collection = client.get_or_create_collection(
        name=collection_name, 
        embedding_function=openai_ef
    )

    indexed_count = 0
    for file in files:
        # Ignore non-code files
        if file['extension'] not in ['py', 'js', 'ts', 'tsx', 'html', 'css', 'java', 'go']:
            continue
            
        content = read_file_content(file['path'])
        
        # Don't index empty files or error messages
        if not content or content.startswith("Error reading file"):
            continue

        # Now "collection" is clearly defined in the same scope
        collection.add(
            documents=[content],
            metadatas=[{"path": file['path'], "name": file['name']}],
            ids=[file['path']]
        )
        indexed_count += 1
        
    return f"Indexed {indexed_count} files successfully."

def query_repo(repo_id: str, question: str):
    """
    Finds the most relevant code snippets for a question.
    """
    collection_name = f"repo_{repo_id.replace('-', '_')}"
    collection = client.get_collection(
        name=collection_name, 
        embedding_function=openai_ef
    )
    
    results = collection.query(
        query_texts=[question],
        n_results=3 
    )
    
    # Return the documents list
    return results['documents'][0] if results['documents'] else []