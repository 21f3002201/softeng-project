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
ACCESS_TOKEN_EXPIRE_MINUTES=
JWT_SECRET_KEY=
JWT_ALGORITHM=
```
- Run `uv sync` to install dependencies mentioned in `backend/pyproject.toml`
- Run `uv run fastapi dev main.py`
- Go to `http://127.0.0.1:8000/docs`
- Test the API using Swagger UI (OpenAPI)

## Frontend
### Steps to Run the Frontend

- Go to `frontend` directory: cd frontend
- Install dependencies: `npm install`
- Start the development server:  `npm run dev`
- Open the URL displayed in the terminal : (typically) `http://localhost:5173`


### Prerequisites

Ensure the following versions are installed:

- Node.js: `v20.17.0`
- npm: `10.8.2`

Frontend Dependencies:

- Vue: `^3.5.25`
- Vue Router: `^5.0.3`
- TailwindCSS: `^3.4.4`

---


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
  
`type/scope/short-description`

Where:
- type → feature, bugfix, refactor, etc.
- scope → frontend or backend
- description → what you’re doing

Example:-
- bugfix/fontend/bugfix-name
- feature/backend/feature-name
