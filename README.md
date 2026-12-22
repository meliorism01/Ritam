# RITAM
Windows Command Prompt, Python 3.11, from this folder:

    python -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
    .venv\Scripts\python -m uvicorn app:app

Open http://localhost:8000 (Ctrl+F5). Needs internet. Stop the server with Ctrl+C.
Optional NVIDIA GPU:
    .venv\Scripts\python -m pip install --upgrade --force-reinstall torch --index-url https://download.pytorch.org/whl/cu124
