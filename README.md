# softeng-project

# How to run?

## Backend

### Setup Environment Variables
- Go to `backend` directory
- Create `.env` file (copy from `.env.example` if available) with the following variables:

```
# Database
DATABASE_HOST=aws-1-ap-south-1.pooler.supabase.com
DATABASE_PORT=5432
DATABASE=postgres
DATABASE_USER=postgres.<your-project-id>
DATABASE_PASSWORD=<your-password>
DATABASE_URL=postgresql://${DATABASE_USER}:${DATABASE_PASSWORD}@${DATABASE_HOST}:${DATABASE_PORT}/${DATABASE}

# JWT
ACCESS_TOKEN_EXPIRE_MINUTES=30
JWT_SECRET_KEY=your-secret-key-here
JWT_ALGORITHM=HS256

# OpenAI (for AI features)
OPENAI_API_KEY=sk-...

# Twilio (for SMS marketing campaigns)
TWILIO_ACCOUNT_SID=AC...
TWILIO_AUTH_TOKEN=your-auth-token
TWILIO_FROM_PHONE=+1234567890

# Marketing safety caps
MARKETING_SMS_MAX_WORDS=20
MARKETING_SMS_MAX_CHARS=150
MARKETING_SMS_MAX_TOKENS=80
```

### Install and Run
- Install dependencies: `uv sync`
- **Easy startup (backend + frontend)**: `.\scripts\start-app.ps1`
  - Starts backend and frontend together
  - Prints all URLs after startup
  - Default URLs:
    - Frontend: `http://localhost:5173`
    - Backend: `http://127.0.0.1:8001`
    - API Docs: `http://127.0.0.1:8001/docs`
- **Manual backend startup**: `cd backend` then `..\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8001`

### AI Features

#### Health Check
- Check backend readiness: `GET http://127.0.0.1:8001/ai/health`
- Deep OpenAI check (requires quota): `GET http://127.0.0.1:8001/ai/health?deep_openai_check=true`

#### Semantic Search
- **Reindex menu dishes** via API:
  - `POST /ai/semantic/reindex-menu`
  - Optional query param: `restaurant_id=<uuid>`
- Requires: OpenAI API key with available embeddings quota

#### Marketing Campaigns (SMS + OpenAI)
- **Restricted to phone:** `7352075812` (for preview/testing)
- **Preview campaign message (manager-scoped)**: 
  ```
  POST /manager/marketing/preview
  Body: { "phone": "7352075812" }
  ```
  - Returns top dishes from that manager's restaurant order history + AI-generated promo message
- **Send campaign (manager-scoped)**:
  ```
  POST /manager/marketing/send
  Body: { "phone": "7352075812" }
  ```
  - Generates message based on customer order history
  - Sends real SMS via Twilio
  - Requires Twilio credentials in `.env`
  - Requires manager login cookie/session

#### Demo Flow / Presentation Notes
- See [docs/presentation-notes.md](docs/presentation-notes.md) for a short step-by-step demo script.
- Use `.\scripts\start-app.ps1`, then use the printed URLs to open app/docs.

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

- Go to `frontend` directory: `cd frontend`
- Install dependencies: `npm install`
- Start the development server:  `npm run dev`
- Open the URL displayed in the terminal: (typically) `http://localhost:5173`

### Features

#### Customer Menu with Semantic Search
- Navigate to **Customer** view → **Menu**
- Search for dishes by typing (e.g., "paneer", "biryani")
- Search triggers AI semantic similarity when typing 2+ characters
- Results show match percentage and add-to-cart functionality
- Requires backend AI health check to pass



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
