from fastapi import FastAPI
from sqlalchemy import text

from app.core.errors import install_error_handlers
from app.database.session import SessionLocal

app = FastAPI(title="Equicate API", version="0.1.0")
install_error_handlers(app)


@app.get("/healthz", tags=["health"])
def healthz() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/readyz", tags=["health"])
def readyz() -> dict[str, str]:
    with SessionLocal() as db:
        db.execute(text("SELECT 1"))
    return {"status": "ready"}
