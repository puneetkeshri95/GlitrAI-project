from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.exc import SQLAlchemyError

from app.api.routes import router
from app.api.routes import upload_directory
from app.db.database import Base, engine
from app.models import job as job_model  # noqa: F401

app = FastAPI(title="Assignment 1 Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://project-sde.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)
app.mount("/uploads", StaticFiles(directory=str(upload_directory)), name="uploads")

try:
	Base.metadata.create_all(bind=engine)
except SQLAlchemyError:
	# Keep app bootable and surface DB issues through endpoint-level error handling.
	pass
