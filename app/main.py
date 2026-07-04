import logging
import subprocess
import sys
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.domain.auth.router import router as auth_router
from app.domain.categories.router import router as categories_router
from app.domain.instructions.router import router as instructions_router
from app.domain.tasks.router import router as tasks_router
from app.domain.uploads.router import router as uploads_router
from app.domain.users.router import router as users_router

logging.basicConfig(level=logging.INFO)

settings = get_settings()

_BACKEND_DIR = Path(__file__).parent.parent


@asynccontextmanager
async def lifespan(app: FastAPI):
    import os
    scripts_dir = os.path.dirname(sys.executable)
    alembic_cmd = os.path.join(scripts_dir, "alembic.exe" if os.name == "nt" else "alembic")
    if os.path.exists(alembic_cmd):
        subprocess.run([alembic_cmd, "upgrade", "head"], check=True, cwd=_BACKEND_DIR)
    else:
        subprocess.run(["alembic", "upgrade", "head"], check=True, cwd=_BACKEND_DIR)
    yield


app = FastAPI(title="Farm Scheduler API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(auth_router)
app.include_router(users_router)
app.include_router(tasks_router)
app.include_router(instructions_router)
app.include_router(uploads_router)
app.include_router(categories_router)
