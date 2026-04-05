from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes.admin import router as routes_admin
from routes.login import router as routes_login
from routes.manager import router as routes_manager
from routes.read_menu import router as routes_read_menu
from routes.item_info import router as routes_item_info
from routes.order import router as routes_order
from routes.cancel_order import router as routes_cancel_order
from routes.update_order_status import router as routes_update_order_status
from routes.wait_staff_notify import router as routes_wait_staff_notify 
from routes.order_summary import router as routes_order_summary 
from routes.bills import router as routes_bills


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Vue dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(routes_login, tags=["Authentication"])
app.include_router(routes_manager, tags=["Users"])
app.include_router(routes_admin, tags=["Restaurants"])
app.include_router(routes_read_menu, tags=["Menu"])
app.include_router(routes_item_info, tags=["Menu"])
app.include_router(routes_order, tags=["Orders"])
app.include_router(routes_cancel_order, tags=["Orders"])
app.include_router(routes_update_order_status, tags=["Orders"])
app.include_router(routes_wait_staff_notify, tags=["Wait Staff"])
app.include_router(routes_order_summary, tags=["Orders"])
app.include_router(routes_bills, tags=["Bills"])
