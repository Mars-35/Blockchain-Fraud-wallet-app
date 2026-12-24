# AI Risk Report setup

Back up your project, then copy these `backend` and `frontend` folders over it.

Changed files: `backend/main.py` (2 lines added), `backend/requirements.txt` (2 lines added),
`frontend/dashboard.html` (1 new section, 1 script tag).
New files: `backend/rag.py`, `backend/explain.py`, `backend/knowledge/*.md`, `frontend/report.js`.

1. `cd backend` then `pip install -r requirements.txt`
2. Add to `backend/.env`:

       LLM_API_KEY=your_key
       LLM_MODEL=model_name_from_your_provider
       # Only for non-OpenAI providers with an OpenAI-compatible API (Groq, Gemini, Ollama)
       LLM_BASE_URL=

3. `uvicorn main:app --reload`, open the dashboard, pick a scan and click Write report.

The first report downloads a small local embedding model, so it needs internet access.
The notes in `knowledge/` are short starters written for this project, not verified research.
Replace or extend them with sourced material, then restart the server.
