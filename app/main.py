import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.chat_routes import router as chat_router
from app.routes.school_routes import router as school_router


logging.basicConfig(level=logging.INFO)

app = FastAPI(title="School Autonomous AI API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router)
app.include_router(school_router)


@app.get("/")
def home():
    return {
        "message": "School Autonomous AI API is running"
    }