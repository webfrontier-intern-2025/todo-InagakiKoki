"""
schemas.py
----------
Pydantic スキーマ（バリデーション用）。

- 入力用スキーマ (TodoCreate, TodoUpdate)
- 出力用スキーマ (TodoOut)

FastAPI のエンドポイントで request/response の型として利用します。
"""

# 実装メモ:
# - `TodoCreate`, `TodoUpdate`, `TodoOut` は FastAPI のエンドポイントで
#   リクエストの検証やレスポンスのシリアライズに使われる。
# - Pydantic のバージョン差により将来的に `orm_mode` の扱いが変わる
#   可能性がある（現在は互換性の警告が出る）。

from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class TodoBase(BaseModel):
    """共通フィールド: title と description"""
    title: str
    description: Optional[str] = None


class TodoCreate(TodoBase):
    """作成リクエスト用スキーマ（必須フィールドを継承）"""
    pass


class TodoUpdate(BaseModel):
    """更新用スキーマ。すべて任意にして部分更新を許す。"""
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None


class TodoOut(TodoBase):
    """レスポンス用スキーマ。ORM オブジェクトを返せるように orm_mode を有効にする。"""
    id: int
    completed: bool
    created_at: datetime

    class Config:
        orm_mode = True
