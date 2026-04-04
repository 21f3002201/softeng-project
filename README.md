# softeng-project

# How to run?
## Backend
- Go to `backend` directory
- Create `.env` like `backend/.env.example` (do in `backend` directory)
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
OPENAI_API_KEY=
```
- Run `uv sync` to install dependencies mentioned in `backend/pyproject.toml`
- Run `uv run fastapi dev main.py`
- Go to `http://127.0.0.1:8000/docs`
- Test the API using Swagger UI (OpenAPI)

### AI Semantic Search Setup
- Check readiness: `GET http://127.0.0.1:8000/ai/health`
- Optional deep OpenAI check: `GET http://127.0.0.1:8000/ai/health?deep_openai_check=true`
- Reindex dish embeddings (PowerShell):
	- `./scripts/reindex-menu-semantic.ps1`
	- Or scoped by restaurant: `./scripts/reindex-menu-semantic.ps1 -RestaurantId <uuid>`

## Frontend
### Prerequisites

Ensure the following versions are installed:

- Node.js: `v20.17.0`
- npm: `10.8.2`

Frontend Dependencies:

- Vue: `^3.5.25`
- Vue Router: `^5.0.3`
- TailwindCSS: `^3.4.4`

---

### Steps to Run the Frontend

- Go to `frontend` directory: cd frontend
- Install dependencies: `npm install`
- Start the development server:  `npm run dev`
- Open the URL displayed in the terminal : (typically) `http://localhost:5173`



# Tech Stack

## Frontend
- VueJs 3
- Tailwind CSS
- Prettier as formatter

  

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
