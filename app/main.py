"""
main.py
-------
FastAPI アプリケーションのエントリポイント。

このファイルの責務（短く）:
- アプリケーションオブジェクトの定義 (`app = FastAPI(...)`)。
- JSON API のルート定義（`/api/todos/`） — CRUD を提供し、入力/出力は `schemas.py` を通す。
- HTML UI のルート定義（`/`, `/create`, `/edit/{id}`, `/delete/{id}`） — Jinja2 テンプレートにデータを渡して画面を返す。
- DB セッションの依存注入（`get_db()`）を定義し、`crud.py` の関数を呼び出す。
- エラーハンドラを定義してテンプレートベースでエラーを表示する。

運用上の注意:
- 開発便宜のため `Base.metadata.create_all(bind=engine)` を実行している（ローカル検証用）。本番では Alembic によるマイグレーション運用が推奨される。

ファイル内の構成の見方:
- 上部: 設定（StaticFiles / Templates のマウント）
- 中央: API セクション（json） → HTML セクション（テンプレート）
- 下部: 例外ハンドラ
"""

from fastapi import FastAPI, Depends, Request, Form, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from . import crud, models, schemas
from .database import SessionLocal, engine, Base

# 開発用にテーブル作成（簡易）
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Todo App")

# 静的ファイルとテンプレートの設定
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")


def get_db():
    """依存注入用の DB セッションを返すジェネレータ。

    エンドポイントで `Depends(get_db)` として使う。
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# -----------------------
# JSON API (REST)
# -----------------------
@app.post("/api/todos/", response_model=schemas.TodoOut)
def api_create_todo(todo: schemas.TodoCreate, db: Session = Depends(get_db)):
    """JSON ボディで受け取った Todo を作成して返す。"""
    return crud.create_todo(db, todo)


@app.get("/api/todos/", response_model=list[schemas.TodoOut])
def api_list_todos(db: Session = Depends(get_db)):
    """Todo 一覧を取得して返す。"""
    return crud.get_todos(db)


@app.get("/api/todos/{todo_id}", response_model=schemas.TodoOut)
def api_get_todo(todo_id: int, db: Session = Depends(get_db)):
    """ID を指定して単一の Todo を取得。存在しなければ 404 を返す。"""
    db_todo = crud.get_todo(db, todo_id)
    if not db_todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    return db_todo


@app.put("/api/todos/{todo_id}", response_model=schemas.TodoOut)
def api_update_todo(todo_id: int, updates: schemas.TodoUpdate, db: Session = Depends(get_db)):
    """部分更新を受け付ける。存在しなければ 404。"""
    db_todo = crud.get_todo(db, todo_id)
    if not db_todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    return crud.update_todo(db, db_todo, updates)


@app.delete("/api/todos/{todo_id}", status_code=204)
def api_delete_todo(todo_id: int, db: Session = Depends(get_db)):
    """指定 ID の Todo を削除する。存在しなければ 404。"""
    db_todo = crud.get_todo(db, todo_id)
    if not db_todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    crud.delete_todo(db, db_todo)
    return


# -----------------------
# HTML (Jinja2) ルート
# -----------------------
@app.get("/")
def index(request: Request, db: Session = Depends(get_db)):
    """トップページ (一覧)。テンプレートに todos を渡す。"""
    todos = crud.get_todos(db)
    return templates.TemplateResponse("index.html", {"request": request, "todos": todos})


@app.post("/create")
async def create(request: Request, title: str = Form(...), description: str = Form(""), db: Session = Depends(get_db)):
    """フォームからの POST を受けて Todo を作成し、リダイレクトで一覧に戻す。"""
    todo_in = schemas.TodoCreate(title=title, description=description)
    crud.create_todo(db, todo_in)
    return RedirectResponse(url="/", status_code=303)


@app.get("/edit/{todo_id}")
def edit_form(request: Request, todo_id: int, db: Session = Depends(get_db)):
    """編集フォームを表示する。存在しない ID は 404。"""
    db_todo = crud.get_todo(db, todo_id)
    if not db_todo:
        raise HTTPException(status_code=404)
    return templates.TemplateResponse("edit.html", {"request": request, "todo": db_todo})


@app.post("/edit/{todo_id}")
async def edit(request: Request, todo_id: int, title: str = Form(...), description: str = Form(""), completed: str = Form(None), db: Session = Depends(get_db)):
    """編集フォームの送信を処理する。checkbox の値は存在時に truthy になるため bool() で変換して更新する。"""
    db_todo = crud.get_todo(db, todo_id)
    if not db_todo:
        raise HTTPException(status_code=404)
    updates = schemas.TodoUpdate(title=title, description=description, completed=bool(completed))
    crud.update_todo(db, db_todo, updates)
    return RedirectResponse(url="/", status_code=303)


@app.post("/delete/{todo_id}")
def delete(todo_id: int, db: Session = Depends(get_db)):
    """削除ボタンからの送信を受けて該当レコードを削除する。"""
    db_todo = crud.get_todo(db, todo_id)
    if not db_todo:
        raise HTTPException(status_code=404)
    crud.delete_todo(db, db_todo)
    return RedirectResponse(url="/", status_code=303)


# -----------------------
# エラーハンドラ
# -----------------------
@app.exception_handler(HTTPException)
def http_exception_handler(request: Request, exc: HTTPException):
    """HTTPException をキャッチしてテンプレートで表示する。開発時は detail をそのまま見せるが、
    本番では表示内容を限定することを検討する。"""
    return templates.TemplateResponse("error.html", {"request": request, "status": exc.status_code, "detail": exc.detail}, status_code=exc.status_code)


@app.exception_handler(Exception)
def unhandled_exception_handler(request: Request, exc: Exception):
    """未処理例外をキャッチする。ここでログ出力してから汎用エラーページを返す。"""
    # In production, log the exception here
    return templates.TemplateResponse("error.html", {"request": request, "status": 500, "detail": "Internal server error"}, status_code=500)
