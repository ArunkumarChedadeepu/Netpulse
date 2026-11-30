# Project Guidelines

## Architecture

- The FastAPI device API lives in `/app`; Pydantic request and response models are in `app/models.py`.
- The React + Vite + TypeScript frontend lives in `/frontend`. Keep API calls in `frontend/src/api/`.
- The frontend talks to the backend using `VITE_API_BASE_URL`; do not hardcode the API URL in UI components.
- Match frontend request and response types to the Pydantic models and routes in `/app`.

## Conventions

- Use functional React components and hooks, with explicit loading and error states for API interactions.
- Keep secrets and local configuration in untracked `.env` files; update the relevant `.env.example` when adding variables.
- Preserve the existing FastAPI service and repository boundaries when changing backend behavior.

## Build and Test

- Run backend tests with `python -m pytest -q`.
- Build the frontend with `cd frontend && npm run build`.
