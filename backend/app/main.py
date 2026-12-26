import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.models import Restaurant, Dish, User

from app.routes.auth import router as auth_router
from app.routes.restaurants import router as restaurant_router
from app.routes.cart import router as cart_router
from app.routes.orders import router as order_router
from app.routes.chat import router as chat_router

from app.mcp.server import mcp


mcp_app = mcp.streamable_http_app()


@asynccontextmanager
async def lifespan(app: FastAPI):

    Base.metadata.create_all(bind=engine)

    async with mcp.session_manager.run():
        yield


app = FastAPI(
    title="Twiggy Commerce API",
    description="Commerce infrastructure powering Genie.",
    version="0.3.0",
    lifespan=lifespan
)


# CORS configuration

origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

frontend_origin = os.getenv("FRONTEND_ORIGIN")

if frontend_origin:
    origins.append(frontend_origin.rstrip("/"))


app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Commerce and authentication routes

app.include_router(auth_router)
app.include_router(restaurant_router)
app.include_router(cart_router)
app.include_router(order_router)
app.include_router(chat_router)


@app.get("/")
def root():

    return {
        "service": "Twiggy Commerce",
        "status": "online",
        "agent": "/api/chat",
        "mcp": "/mcp",
        "version": "0.3.0"
    }


# Mount MCP after the REST API routes.

app.mount("/", mcp_app)