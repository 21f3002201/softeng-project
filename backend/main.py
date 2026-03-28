from fastapi import FastAPI

from routes.admin import router as routes_admin
from routes.login import router as routes_login
from routes.logout import router as routes_logout
from routes.manager import router as routes_manager

app = FastAPI()

app.include_router(routes_login, tags=["Authentication"])
app.include_router(routes_logout, tags=["Authentication"])
app.include_router(routes_manager, tags=["Users"])
app.include_router(routes_admin, tags=["Restaurants"])
