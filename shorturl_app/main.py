import os
import secrets
import sqlite3
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl

DATA_DIR = os.getenv("DATA_DIR", "data")
os.makedirs(DATA_DIR, exist_ok=True)
DB_PATH = os.path.join(DATA_DIR, "shorturl.db")


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS urls (
                short_id TEXT PRIMARY KEY,
                full_url TEXT NOT NULL UNIQUE,
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            )
            """
        )


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Short URL Service", version="1.0.0", lifespan=lifespan)


class ShortenRequest(BaseModel):
    url: HttpUrl


class ShortenResponse(BaseModel):
    short_id: str
    short_url: str
    full_url: str


def generate_short_id(length: int = 8) -> str:
    return secrets.token_urlsafe(6)[:length]


@app.post("/shorten", status_code=201, response_model=ShortenResponse)
def shorten(payload: ShortenRequest, request: Request) -> ShortenResponse:
    full_url = str(payload.url)
    base_url = str(request.base_url).rstrip("/")

    with get_connection() as conn:
        existing = conn.execute(
            "SELECT short_id FROM urls WHERE full_url = ?", (full_url,)
        ).fetchone()
        if existing is not None:
            short_id = existing["short_id"]
        else:
            while True:
                candidate = generate_short_id()
                if conn.execute(
                    "SELECT 1 FROM urls WHERE short_id = ?", (candidate,)
                ).fetchone() is None:
                    break
            conn.execute(
                "INSERT INTO urls (short_id, full_url) VALUES (?, ?)",
                (candidate, full_url),
            )
            short_id = candidate

    return ShortenResponse(
        short_id=short_id,
        short_url=f"{base_url}/{short_id}",
        full_url=full_url,
    )


@app.get("/{short_id}", response_class=RedirectResponse)
def redirect(short_id: str) -> RedirectResponse:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT full_url FROM urls WHERE short_id = ?", (short_id,)
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Short link not found")
    return RedirectResponse(url=row["full_url"], status_code=307)


@app.get("/stats/{short_id}")
def stats(short_id: str) -> dict:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT short_id, full_url, created_at FROM urls WHERE short_id = ?",
            (short_id,),
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Short link not found")
    return {
        "short_id": row["short_id"],
        "full_url": row["full_url"],
        "created_at": row["created_at"],
    }
