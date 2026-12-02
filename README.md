# JobHunterAgents

A modular Python workspace for academic and industrial job discovery, matching and human-reviewed applications. The initial release is a dashboard scaffold, not a functioning job discovery agent.

## Quick start (Windows PowerShell)

Open this folder in VS Code. With uv installed:

```powershell
uv python install 3.12
uv lock
uv sync
uv run jobhunter
uv run streamlit run dashboard.py
```

Open http://localhost:8501. Commit the generated `uv.lock` to Git. In VS Code select `.venv/Scripts/python.exe` as the interpreter.

## Checks

```powershell
uv run ruff check .
uv run ruff format --check .
uv run pytest
```

## Docker (optional)

After generating `uv.lock`, with Docker running:

```powershell
docker compose up --build
```

The dashboard binds to localhost only. A public deployment needs authentication, HTTPS, persistent storage and a privacy review. No cloud account is needed for local use.

## Architecture

See [architecture](docs/architecture.md). No API keys, real vacancies, personal records or automatic submission capabilities are included. Keep credentials and candidate documents outside Git. Review staged files before committing.

## Roadmap

1. Dashboard and project foundation.
2. Configuration, persistence and source adapters.
3. LLM tools and agent orchestration.
4. Matching and human-reviewed application preparation.
5. API, workers and secure deployment as needed.

License: not yet selected. Do not assume an open-source license until the owner chooses one.
