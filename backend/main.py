from fastapi import FastAPI

from routes.restaurant import router as routes_restaurant
from routes.user import router as routes_user
from routes.menu import router as routes_menu
from routes.staffs import router as routes_staffs

app = FastAPI()

app.include_router(routes_user)
app.include_router(routes_restaurant)
app.include_router(routes_menu)
app.include_router(routes_staffs)
