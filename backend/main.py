from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes.login import router as login_router
from routes.logout import router as logout_router
from routes.admin import router as admin_router
from routes.manager import router as manager_router
from routes.waiter import router as waiter_router
from routes.kitchen import router as kitchen_router
from routes.cashier import router as cashier_router
from routes.customer import router as customer_router
from routes.chat import router as chat_router
from routes.ai import router as ai_router
app = FastAPI(title="RestroOps API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
       "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
    ],
    #allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(login_router)
app.include_router(logout_router)
app.include_router(admin_router)
app.include_router(manager_router)
app.include_router(waiter_router)
app.include_router(kitchen_router)
app.include_router(cashier_router)
app.include_router(customer_router)
app.include_router(chat_router)
app.include_router(ai_router)

@app.get("/health")
def health():
    return {"status": "ok"}