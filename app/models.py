"""
models.py
---------
SQLAlchemy のモデル定義。アプリで使うテーブルスキーマをここで定義する。

現状は `Todo` テーブルのみを持つシンプルな設計。
将来、ユーザ管理やタグ、期限などを追加する場合はここにモデルを追加・リレーションを張る。
"""

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text
from datetime import datetime
from .database import Base


class Todo(Base):
    """Todo アイテムを表す ORM モデル。

    フィールド:
    - id: 主キー
    - title: タスクのタイトル（必須）
    - description: 任意の説明
    - completed: 完了フラグ
    - created_at: 作成日時（自動設定）
    """
 
    # 実装メモ:
    # - このファイルは DB のスキーマ（ソースオブジェクト）として振る舞う。
    # - 変更を加えたら Alembic のマイグレーションを生成/確認して適用すること。
    # - `created_at` は Python 側で UTC 時刻を既定にしている（DB レベルでのタイムゾーンは扱っていない）。
    __tablename__ = "todos"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    completed = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
