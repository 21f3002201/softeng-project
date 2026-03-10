from fastapi import FastAPI

from routes.login import router as routes_login
from routes.restaurant import router as routes_restaurant
from routes.user import router as routes_user

app = FastAPI()

app.include_router(routes_login, tags=["Authentication"])
app.include_router(routes_user, tags=["Users"])
app.include_router(routes_restaurant, tags=["Restaurants"])
