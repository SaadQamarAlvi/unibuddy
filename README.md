# UniBuddy

Student-powered university platform built with Python, Django, Bootstrap 5, and Celery/Redis.

## Phase 1 Setup (Windows)

```powershell
python -m venv .venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Open the `unibuddy` folder in **VS Code** or **Cursor** and select `.venv` as your Python interpreter.
