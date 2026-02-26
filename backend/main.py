from fastapi import FastAPI


from routes.user import router as routes_user

app = FastAPI()

app.include_router(routes_user)
