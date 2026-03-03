from fastapi import FastAPI

from routes.restaurant import router as routes_restaurant
from routes.user import router as routes_user

app = FastAPI()

app.include_router(routes_user)
app.include_router(routes_restaurant)
