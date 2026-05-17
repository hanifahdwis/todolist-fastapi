from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from typing import List

import models
from database import engine, get_db
from schemas import SignUpRequest, Token, UserOut, TodoCreate, TodoOut
from auth import hash_password, verify_password, create_token, get_current_user, require_admin
from models import User, Todo

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="TodoList API – PBKK Auth & Authz")

@app.post("/signup", response_model=UserOut, status_code=201, tags=["Auth"])
def signup(body: SignUpRequest, db: Session = Depends(get_db)):
    """Daftar akun baru sebagai user biasa."""
    if db.query(User).filter(User.username == body.username).first():
        raise HTTPException(status_code=400, detail="Username already taken")

    user = User(
        username        = body.username,
        hashed_password = hash_password(body.password),
        role            = "user",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

@app.post("/login", response_model=Token, tags=["Auth"])
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """
    Login dan dapat Bearer JWT.
    → 401 kalau username/password salah.
    """
    user = db.query(User).filter(User.username == form.username).first()
    if not user or not verify_password(form.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return {"access_token": create_token(user.username, user.role), "token_type": "bearer"}

@app.post("/todos", response_model=TodoOut, status_code=201, tags=["Todos"])
def add_task(
    body: TodoCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Tambah todo untuk user yang sedang login.
    → 401 kalau tidak login.
    """
    todo = Todo(title=body.title, owner_id=current_user.id)
    db.add(todo)
    db.commit()
    db.refresh(todo)
    return todo

@app.get("/todos", response_model=List[TodoOut], tags=["Todos"])
def view_tasks(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Lihat daftar todo.
    - user  → hanya milik sendiri.
    - admin → semua todo semua user.
    → 401 kalau tidak login.
    """
    if current_user.role == "admin":
        return db.query(Todo).all()
    return db.query(Todo).filter(Todo.owner_id == current_user.id).all()

@app.get("/todos/user/{user_id}", response_model=List[TodoOut], tags=["Todos"])
def view_tasks_by_user(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Lihat todo milik user tertentu (by ID).
    - admin → boleh lihat siapa saja.
    - user  → hanya boleh lihat milik sendiri.
    → 401 kalau tidak login.
    → 403 kalau user coba lihat punya orang lain.
    """
    if current_user.role != "admin" and current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access forbidden – you can only view your own todos",
        )
    return db.query(Todo).filter(Todo.owner_id == user_id).all()

@app.get("/users", response_model=List[UserOut], tags=["Admin"])
def list_users(
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """
    Lihat semua user yang terdaftar.
    → 401 kalau tidak login.
    → 403 kalau bukan admin.
    """
    return db.query(User).all()