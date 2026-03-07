import os

def parse_repo_structure(repo_path):

    structure = []

    for root, dirs, files in os.walk(repo_path):

        for file in files:

            full_path = os.path.join(root, file)

            structure.append({
                "name": file,
                "path": full_path,
                "extension": file.split(".")[-1]
            })

    return structure
def read_file_content(file_path: str):
    try:
        # We use errors="ignore" to avoid crashing on binary files (like images/PDFs)
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    except Exception as e:
        return f"Error reading file: {str(e)}"