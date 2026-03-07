import os
import uuid
from git import Repo

REPO_DIR = "repos"

def clone_repo(repo_url: str):
    
    repo_id = str(uuid.uuid4())
    
    repo_path = os.path.join(REPO_DIR, repo_id)

    Repo.clone_from(repo_url, repo_path)

    return {
        "repo_id": repo_id,
        "path": repo_path
    }
