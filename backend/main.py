from fastapi import FastAPI

from routes.admin import router as routes_admin
from routes.login import router as routes_login
from routes.manager import router as routes_manager
from routes.ai_ranking import router as routes_ai_ranking

app = FastAPI()

# Add CORS middleware
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(routes_login, tags=["Authentication"])
app.include_router(routes_manager, tags=["Users"])
app.include_router(routes_admin, tags=["Restaurants"])
app.include_router(routes_ai_ranking, tags=["AI Ranking"])
