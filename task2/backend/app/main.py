from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.router import router
from app.logging import configure_logging
from app.settings import settings

configure_logging()

app = FastAPI(
    title="Reports API"
)

app.include_router(router, prefix="")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)