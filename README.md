# softeng-project

# How to run?
## Backend
- Go to `backend` directory
- Create .env like this (do in `backend` directory)
```
DATABASE_HOST=
DATABASE_PORT=
DATABASE=
DATABASE_USER=
DATABASE_PASSWORD=
DATABASE_URL=postgresql://${DATABASE_USER}:${DATABASE_PASSWORD}@${DATABASE_HOST}:${DATABASE_PORT}/${DATABASE}
```
- Run `uv sync` to install dependencies mentioned in `backend/pyproject.toml`
- Run `uv run fastapi dev main.py`
- Go to `http://127.0.0.1:8000/docs`
- Test the API using Swagger UI (OpenAPI)
## Frontend

# Tech Stack

## Frontend
- VueJs 3
- Deno Js Runtime
- Tailwind CSS

# Backend
- FastApi

# Database
- PostgreSQL

# Runtime
- nodejs (for js)
- uv (for python)

# Formatters
- Prettier
- Ruff (for python)
  
# Git Branch Rules
- main : Production
- develop : Development
- bugfixes/bugfixes-name
- features/feature-name
