
# Agentic RAG Schedule Assistant

A complete academic mini-project that manages a user's schedule for the next 30 days.

## Features

- Sample schedule containing meetings, workshops, tasks and appointments.
- ChromaDB vector database for schedule retrieval.
- Basic RAG pipeline using semantic retrieval plus deterministic date/time filtering.
- Agentic controller that decides whether to:
  - `get_schedule`
  - `update_schedule`
- Supports:
  - "What do I have scheduled tomorrow?"
  - "Am I free Friday afternoon?"
  - "Add a meeting on August 25 at 3 PM."
  - "Move my meeting from 2 PM to 4 PM."
  - "Remove my meeting..."
- Streamlit web UI.
- Ready for Streamlit Community Cloud deployment.

## Project structure

```text
agentic-rag-schedule-assistant/
├── app.py
├── requirements.txt
├── README.md
├── deployment_url.txt
├── .gitignore
├── .streamlit/
│   └── config.toml
├── data/
│   └── schedule.json
└── chroma_db/
```

## 1. Install Python

Use Python 3.11 or 3.12.

## 2. Create the environment

Windows:

```bash
py -m venv .venv
.venv\Scripts\activate
```

## 3. Install packages

```bash
py -m pip install -r requirements.txt
```

If `py` is unavailable, use:

```bash
python -m pip install -r requirements.txt
```

## 4. Run locally

From the project root:

```bash
streamlit run app.py
```

Open the local URL shown by Streamlit.

## 5. Test

Try:

1. What do I have scheduled tomorrow?
2. Am I free Friday afternoon?
3. Add a meeting on August 25 at 3 PM.
4. Move my meeting from 2 PM to 4 PM.
5. Remove my workshop.

## 6. GitHub

Create a new GitHub repository, then run:

```bash
git init
git add .
git commit -m "Build Agentic RAG Schedule Assistant"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/agentic-rag-schedule-assistant.git
git push -u origin main
```

## 7. Deploy with Streamlit Community Cloud

1. Sign in to Streamlit Community Cloud with GitHub.
2. Click **Create app**.
3. Select your repository.
4. Branch: `main`
5. Main file: `app.py`
6. Choose an app subdomain if desired.
7. Click **Deploy**.
8. Copy the generated `https://....streamlit.app` URL.
9. Put that URL in `deployment_url.txt`.

## Architecture

```text
User
  |
  v
Streamlit UI
  |
  v
Agentic Controller
  |-----------------------------|
  |                             |
  v                             v
get_schedule                update_schedule
  |                             |
  v                             v
ChromaDB Vector Store       schedule.json
  |
  v
Relevant schedule context
  |
  v
Natural-language response
```

## RAG flow

1. Schedule events are converted to text documents.
2. Documents are indexed in ChromaDB.
3. A user question is embedded and searched against the vector collection.
4. Relevant schedule events are retrieved.
5. Date/time rules provide reliable filtering for queries such as tomorrow, Friday afternoon, etc.
6. The agent returns a concise answer.

## Important deployment note

The app is designed as a single-user academic/demo application. Streamlit Community Cloud does not provide a durable database for arbitrary local file writes. For a production application, replace `schedule.json` with PostgreSQL, Supabase, Firebase, or another persistent backend.
