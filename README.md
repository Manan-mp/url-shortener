# URL Shortener API

FastAPI URL shortener with PostgreSQL, Docker, and GitHub Actions CI.

## Local setup

1. Copy the configuration template:

   ```zsh
   cp api/.env.example api/.env
   ```

2. Set every required value in `api/.env`. `JWT_SECRET` must be a unique value of at least 32 characters. Never commit this file.
3. Start PostgreSQL, install dependencies, and apply migrations:

   ```zsh
   cd api
   .venv/bin/pip install -r requirements-dev.txt
   .venv/bin/alembic upgrade head
   ```

4. Start the service and verify it:

   ```zsh
   .venv/bin/uvicorn app.main:app --reload
   curl -i http://127.0.0.1:8000/health
   ```

The service fails at startup when a required setting is missing or invalid. This is intentional: fix the configuration before accepting traffic.

## Environment rules

- Use `api/.env` only for local development.
- Use platform-provided environment variables for staging and production.
- Runtime environment variables override `.env` values.
- The Docker image never includes `.env`; inject configuration when the container starts.
- Use `/live` to check process health and `/ready` to check database connectivity.
