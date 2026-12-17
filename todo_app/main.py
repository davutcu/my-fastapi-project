import os
import sqlite3
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

DATA_DIR = os.getenv("DATA_DIR", "data")
os.makedirs(DATA_DIR, exist_ok=True)
DB_PATH = os.path.join(DATA_DIR, "todo.db")


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                completed INTEGER NOT NULL DEFAULT 0
            )
            """
        )


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="ToDo Service", version="1.0.0", lifespan=lifespan)


class ItemCreate(BaseModel):
    title: str
    description: str | None = None
    completed: bool = False


class ItemUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    completed: bool | None = None


def row_to_dict(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "title": row["title"],
        "description": row["description"],
        "completed": bool(row["completed"]),
    }


@app.post("/items", status_code=201)
def create_item(item: ItemCreate) -> dict:
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO items (title, description, completed) VALUES (?, ?, ?)",
            (item.title, item.description, int(item.completed)),
        )
        new_id = cursor.lastrowid
    return get_item(new_id)


@app.get("/items")
def list_items() -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM items ORDER BY id").fetchall()
    return [row_to_dict(row) for row in rows]


@app.get("/items/{item_id}")
def get_item(item_id: int) -> dict:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return row_to_dict(row)


@app.put("/items/{item_id}")
def update_item(item_id: int, item: ItemUpdate) -> dict:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Item not found")
        new_title = item.title if item.title is not None else row["title"]
        new_description = (
            item.description if item.description is not None else row["description"]
        )
        new_completed = (
            int(item.completed) if item.completed is not None else row["completed"]
        )
        conn.execute(
            "UPDATE items SET title = ?, description = ?, completed = ? WHERE id = ?",
            (new_title, new_description, new_completed, item_id),
        )
    return get_item(item_id)


@app.delete("/items/{item_id}", status_code=200)
def delete_item(item_id: int) -> dict:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Item not found")
        conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
    return {"detail": f"Item {item_id} deleted"}
