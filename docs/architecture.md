# Architecture

## Current release

`dashboard.py` launches the Streamlit presentation module. `settings.py` defines independent search defaults. The package entry point, tests and deployment configuration are separate. No services or live data are connected.

## Planned boundaries

- Source adapters: retrieve and normalize listings, respecting access restrictions.
- Storage: deduplicate records and track application state.
- Services: deterministic filtering, ranking and workflow rules.
- Agents: model-backed interpretation and tool calls through defined interfaces.
- API: expose application services when a separate backend is justified.
- Worker: execute scheduled discovery independently of dashboard requests.

Start with a modular monolith; introduce PostgreSQL, FastAPI and independent workers only as the requirements justify them. Require human approval for submissions and treat retrieved job descriptions as untrusted input. Never publish personal candidate information or credentials.
