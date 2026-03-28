from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes.ai_ranking import router as routes_ai_ranking
from routes.admin import router as routes_admin
from routes.billing import router as routes_billing
from routes.kitchen import router as routes_kitchen
from routes.login import router as routes_login
from routes.logout import router as routes_logout
from routes.manager import router as routes_manager

app = FastAPI()

app.add_middleware(
	CORSMiddleware,
	allow_origins=[
		"http://localhost:3000",
		"http://127.0.0.1:3000",
		"http://localhost:5173",
		"http://127.0.0.1:5173",
		"http://localhost:5174",
		"http://127.0.0.1:5174",
	],
	allow_credentials=True,
	allow_methods=["*"],
	allow_headers=["*"],
)

app.include_router(routes_login, tags=["Authentication"])
app.include_router(routes_logout, tags=["Authentication"])
app.include_router(routes_manager, tags=["Users"])
app.include_router(routes_admin, tags=["Restaurants"])
app.include_router(routes_kitchen, tags=["Kitchen"])
app.include_router(routes_billing, tags=["Billing"])
app.include_router(routes_ai_ranking)
