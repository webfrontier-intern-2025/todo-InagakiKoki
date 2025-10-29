"""
crud.py
-------
DB 操作用の関数群をまとめたモジュール。ビジネスロジックではなく、純粋に DB 操作だけを行う。

各関数は SQLAlchemy の `Session` を受け取り、テストしやすい構造にしている。
"""

# 実装メモ:
# - ここでは DB セッションを直接操作してコミットまで行う。トランザクション境界や複雑な
#   ビジネスルールはサービス層に切り出すとテストしやすくなる。
# - 単体テストでは `SessionLocal()` の代わりにテスト用のトランザクションや in-memory
#   SQLite を使うと副作用を抑えられる（現状 tests は TestClient 経由で統合的に検証）。

from sqlalchemy.orm import Session
from . import models, schemas


def get_todo(db: Session, todo_id: int):
    """ID を指定して Todo を取得する。見つからなければ None を返す。"""
    return db.query(models.Todo).filter(models.Todo.id == todo_id).first()


def get_todos(db: Session, skip: int = 0, limit: int = 100):
    """作成日時の降順で Todo 一覧を取得する。ページネーション用に skip/limit を受け取る。"""
    return db.query(models.Todo).order_by(models.Todo.created_at.desc()).offset(skip).limit(limit).all()


def create_todo(db: Session, todo: schemas.TodoCreate):
    """Todo を新規作成してコミットし、作成したオブジェクトを返す。"""
    db_todo = models.Todo(title=todo.title, description=todo.description)
    db.add(db_todo)
    db.commit()
    db.refresh(db_todo)
    return db_todo


def update_todo(db: Session, db_todo: models.Todo, updates: schemas.TodoUpdate):
    """既存の Todo オブジェクトに対して部分更新を行い、コミットして返す。"""
    if updates.title is not None:
        db_todo.title = updates.title
    if updates.description is not None:
        db_todo.description = updates.description
    if updates.completed is not None:
        db_todo.completed = updates.completed
    db.commit()
    db.refresh(db_todo)
    return db_todo


def delete_todo(db: Session, db_todo: models.Todo):
    """指定オブジェクトを削除してコミットする。戻り値は無し。"""
    db.delete(db_todo)
    db.commit()
