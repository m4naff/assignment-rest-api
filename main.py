import sqlite3
from contextlib import asynccontextmanager, closing
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, HTTPException, Path as PathParam, Query, Response
from pydantic import BaseModel, ConfigDict, Field


BookId = Annotated[int, PathParam(ge=1, le=2**63-1)]


class BookInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    title: str = Field(min_length=1, max_length=200, examples=["Dəli Kür"])
    author: str = Field(min_length=1, max_length=120, examples=["İsmayıl Şıxlı"])


class Book(BookInput):
    id: int


def create_app(database: Path) -> FastAPI:
    def connect():
        db = sqlite3.connect(database)
        db.row_factory = sqlite3.Row
        return db

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        with closing(connect()) as db, db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS books (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    author TEXT NOT NULL
                )
            """)
        yield

    api = FastAPI(title="Kitab kataloqu", version="1.0.0", lifespan=lifespan,
                  description="Kitabları əlavə edin, siyahıya baxın və məlumatları yeniləyin.")

    def required(row):
        if row is None:
            raise HTTPException(404, "Kitab tapılmadı")
        return dict(row)

    @api.post("/books", status_code=201, summary="Kitab əlavə et")
    def create(book: BookInput, response: Response) -> Book:
        with closing(connect()) as db, db:
            cursor = db.execute("INSERT INTO books(title, author) VALUES (?, ?)",
                                (book.title, book.author))
            response.headers["Location"] = f"/books/{cursor.lastrowid}"
            return Book(id=cursor.lastrowid, **book.model_dump())

    @api.get("/books", summary="Kitabları siyahıla")
    def list_books(limit: Annotated[int, Query(ge=1, le=100)] = 20,
                   offset: Annotated[int, Query(ge=0, le=2**63-1)] = 0) -> list[Book]:
        with closing(connect()) as db:
            rows = db.execute("SELECT * FROM books ORDER BY id LIMIT ? OFFSET ?",
                              (limit, offset))
            return [Book(**dict(row)) for row in rows]

    @api.get("/books/{book_id}", summary="Bir kitabı göstər")
    def get(book_id: BookId) -> Book:
        with closing(connect()) as db:
            row = db.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
            return Book(**required(row))

    @api.put("/books/{book_id}", summary="Kitabın məlumatlarını yenilə")
    def update(book_id: BookId, book: BookInput) -> Book:
        with closing(connect()) as db, db:
            row = db.execute(
                "UPDATE books SET title = ?, author = ? WHERE id = ? RETURNING *",
                (book.title, book.author, book_id),
            ).fetchone()
            return Book(**required(row))

    @api.delete("/books/{book_id}", status_code=204, summary="Kitabı sil")
    def delete(book_id: BookId) -> Response:
        with closing(connect()) as db, db:
            required(db.execute("DELETE FROM books WHERE id = ? RETURNING id",
                                (book_id,)).fetchone())
        return Response(status_code=204)

    return api


app = create_app(Path(__file__).with_name("books.sqlite3"))
