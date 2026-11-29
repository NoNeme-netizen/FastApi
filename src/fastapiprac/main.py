import json
from pathlib import Path

import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(
    title="FastAPIPractice",
    description="First FastAPI application",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Путь к data.json рядом с main.py (работает при любом способе запуска)
DATA_FILE = Path(__file__).parent / "data.json"

with open(DATA_FILE, "r", encoding="utf-8") as f:
    data = json.load(f)


class Book(BaseModel):
    id: int
    title: str
    author: str
    year: int
    genre: str
    price: float
    in_stock: bool


def save_data():
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


# Получить все книги
@app.get("/books", response_model=list[Book])
async def get_books():
    return data["books"]


# Получить книгу по ID
@app.get("/books/{book_id}", response_model=Book)
async def get_book(book_id: int):
    for book in data["books"]:
        if book["id"] == book_id:
            return book
    raise HTTPException(status_code=404, detail="Книга не найдена")


# Добавить книгу
@app.post("/books", response_model=Book)
async def add_book(new_book: Book):
    for book in data["books"]:
        if book["id"] == new_book.id:
            raise HTTPException(status_code=400, detail="Книга с таким id уже существует")
    data["books"].append(new_book.model_dump())
    save_data()
    return new_book


# Удалить книгу по ID
@app.delete("/books/{book_id}")
async def delete_book(book_id: int):
    for book in data["books"]:
        if book["id"] == book_id:
            data["books"].remove(book)
            save_data()
            return {"message": f"Книга с id={book_id} удалена"}
    raise HTTPException(status_code=404, detail="Книга не найдена")


# Обновить книгу по ID
@app.put("/books/{book_id}", response_model=Book)
async def update_book(book_id: int, updated_book: Book):
    for i, book in enumerate(data["books"]):
        if book["id"] == book_id:
            new_data = updated_book.model_dump()
            new_data["id"] = book_id
            data["books"][i] = new_data
            save_data()
            return new_data
    raise HTTPException(status_code=404, detail="Книга не найдена")


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)