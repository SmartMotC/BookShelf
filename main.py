from fastapi import FastAPI, Form, File, UploadFile
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import uvicorn
import shutil
from pathlib import Path

app = FastAPI()

UPLOAD_DIR = Path("picture")
UPLOAD_DIR.mkdir(exist_ok=True)

book_title = [
    {"id": 1, "name": "Python", "author": "Me", "pages": 364, "image": "python.jpg"},
    {"id": 2, "name": "PythonHacker", "author": "You", "pages": 235, "image": "pythonhacker.jpg"},
    {"id": 3, "name": "C++", "author": "Pickford", "pages": 125, "image": "c++.jpg"}
]

#Условные данные!
register_title = [
    {"id": 1, "email": "my@gmail.com", "password": "1234"},
    {"id": 2, "email": "goodnes@gmail.com", "password": "net23"},
    {"id": 3, "email": "build@gmail.com", "password": "goba456"}
]

class Book(BaseModel):  # Оставляем для других целей
    email: str
    password: str

# ✅ КРИТИЧНО ДЛЯ КАРТИНОК - ОДНА СТРОКА!
app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/picture", StaticFiles(directory="picture"), name="picture")  # ← КАРТИНКИ!

@app.get("/api/books", tags=["Книги"])
def get_books():
    return book_title

@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def main_page():
    try:
        with open("static/index.html", "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return {"error": "Создайте папку static и положите туда index.html"}

@app.get("/", summary="Book", tags=["Книги"])
def start():
    return book_title

@app.get("/books/{books_id}", tags=["Книги"])
def book_id(books_id: int):
    if books_id == 0:
        return ("Такой книги нет!")
    return book_title[books_id - 1]

@app.post("/books/add_books", tags=["Книги"])
async def add_book(
        name: str = Form(..., description="Название книги (обязательно)"),
        author: str = Form(..., description="ФИО автора"),
        pages: int = Form(..., gt=0, description="Количество страниц (>0)"),
        image: UploadFile = File(description="Обложка JPG/PNG (обязательно)")
):
    image_filename = None
    if image:
        image_filename = f"book_{len(book_title) + 1}.jpg"
        image_path = UPLOAD_DIR / image_filename
        with open(image_path, "wb") as f:
            shutil.copyfileobj(image.file, f)

    book_title.append({
        "id": len(book_title) + 1,
        "name": name,
        "author": author,
        "pages": pages,
        "image": image_filename  # ← УБРАЛИ picture/ из пути!
    })
    return {"message": "Книга добавлена с картинкой!"}

@app.get("/admins/{user_id}", tags=["Админ панель"])
def get_users(user_id: int):
    if user_id == 0:
        return("Такого id нет!")
    return register_title[user_id - 1]

@app.post("/users/add_users", tags=["Админ панель"])
def registration(
        email: str = Form(..., description="Email (обязательно)"),
        password: str = Form(..., description="Password (обязательно)"),
):
    if '@' not in email:
        return("Нет @!")
    register_title.append({
        "id": len(register_title) + 1,
        "email": email,
        "password": password
    })
    return ("Аккаунт зарегестрирован!")

if __name__ == "__main__":
    uvicorn.run("main:app", reload=True)
