"""
database.py
----------------
SQLAlchemy のエンジンとセッション、Base を定義するモジュール。

目的:
- ローカル開発では SQLite を使い、ファイル `todo.db` に永続化する。
- 接続時に WAL (Write-Ahead Logging) を有効化して同時読み書きを改善する。完全な同時書き込み保証はされないため、本番では PostgreSQL などの RDB を推奨する。

このモジュールは以下を提供します:
- `engine` : SQLAlchemy Engine
- `SessionLocal` : セッションファクトリ (依存注入で使用)
- `Base` : モデルの declarative base (alembic の target_metadata に使う)
"""

# 使い方メモ:
# - アプリ内では `from app.database import SessionLocal, engine, Base` を読み込み、
#   `get_db()` のような依存注入から `SessionLocal()` を使ってセッションを得る。
# - Alembic の `env.py` はここから `Base.metadata` を参照して自動差分を取るようになっている。

from pathlib import Path
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, declarative_base

# データベースファイルはプロジェクトルートの todo.db を使用
BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR.parent / "todo.db"
DATABASE_URL = f"sqlite:///{DATABASE_PATH}"

# SQLite 用のエンジンを作成
engine = create_engine(
    DATABASE_URL,
    # SQLite を同期的に使用する際に必要
    connect_args={"check_same_thread": False},
    pool_pre_ping=True,
)


@event.listens_for(engine, "connect")
def _enable_sqlite_wal(dbapi_connection, connection_record):
    """接続確立時に WAL モードを有効化する（best-effort）。

    WAL にすると読み取りと書き込みの競合が緩和されるが、
    マルチプロセスでの大量書き込み時の問題を完全に解消するわけではない。
    """
    try:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA journal_mode=WAL;")
        cursor.close()
    except Exception:
        # best-effort、何らかの環境で失敗しても起動は続行する
        pass


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()
