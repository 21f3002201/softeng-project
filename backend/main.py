from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes.login import router as login_router
from routes.admin import router as admin_router
from routes.manager import router as manager_router

app = FastAPI(title="RestroOps API")

# ── CORS ──────────────────────────────────────────────────────────────────────
# Allow the Nuxt dev server. Add your production domain here too.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,   # Required for cookies
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(login_router)
app.include_router(admin_router)
app.include_router(manager_router)


@app.get("/health")
def health():
    return {"status": "ok"}