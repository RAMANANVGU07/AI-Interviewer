# AI Interviewer

Resume-aware text interview MVP built with FastAPI, SQLite, Groq, and PyMuPDF.

## Run

Run the FastAPI app directly on port 8765:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
copy .env.example .env
python -m uvicorn app.main:app --reload
```

Run the combined Streamlit + FastAPI app on port 8501:

```powershell
python -m streamlit run app/streamlit_app.py --server.port 8501
```

Open http://127.0.0.1:8765/ for the FastAPI project showcase homepage, or http://127.0.0.1:8501/ for the Streamlit-hosted frontend. The FastAPI dashboard route is available at `/dashboard`; the combined Streamlit app serves backend routes under `/backend`.

To enable Groq-powered resume analysis and evaluation, set `GROQ_API_KEY` in `.env`. Without a key, the app uses clearly bounded deterministic fallbacks so the workflow remains demonstrable.

## Video mode

Video mode creates a Beyond Presence Managed Agent using an available account avatar, embeds its official managed-room page, and retrieves the completed conversation transcript for Groq-based answer evaluation. Configure `BEYOND_PRESENCE_API_KEY` in `.env`. The avatar and interview agent are created through the official API at the time a video interview is created. Provider plan limits and usage may apply.

The candidate must end the avatar call in the embedded player before selecting **Call finished — generate my report**. Microphone and camera access are required. If the provider cannot return a completed transcript, the app displays the provider error and lets the user retry.

## Tests

```powershell
python -m pytest -q
```
