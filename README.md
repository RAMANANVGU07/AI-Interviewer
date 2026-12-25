# AI Interviewer

Resume-aware text interview MVP built with FastAPI, SQLite, Groq, and PyMuPDF.

## Run

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
copy .env.example .env
python -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8765/ for the project showcase homepage. Use its **Go to Dashboard** button (or open http://127.0.0.1:8765/dashboard) to enter the existing interview application. The dashboard starts with its existing **Practice mode / Start interview** screen; that is the interview workflow, not the public homepage.

To enable Groq-powered resume analysis and evaluation, set `GROQ_API_KEY` in `.env`. Without a key, the app uses clearly bounded deterministic fallbacks so the workflow remains demonstrable.

## Video mode

Video mode creates a Beyond Presence Managed Agent using an available account avatar, embeds its official managed-room page, and retrieves the completed conversation transcript for Groq-based answer evaluation. Configure `BEYOND_PRESENCE_API_KEY` in `.env`. The avatar and interview agent are created through the official API at the time a video interview is created. Provider plan limits and usage may apply.

The candidate must end the avatar call in the embedded player before selecting **Call finished — generate my report**. Microphone and camera access are required. If the provider cannot return a completed transcript, the app displays the provider error and lets the user retry.

## Tests

```powershell
python -m pytest -q
```
