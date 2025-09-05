import os
from typing import Optional
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from dotenv import load_dotenv

load_dotenv()

def get_engine() -> Engine:
    PGUSER = os.getenv("POSTGRES_USER","travel_user")
    PGPASS = os.getenv("POSTGRES_PASSWORD","travel_pass")
    PGDB   = os.getenv("POSTGRES_DB","travel_db")
    PGHOST = os.getenv("POSTGRES_HOST","localhost")
    PGPORT = os.getenv("POSTGRES_PORT","5433")
    DATABASE_URL = f"postgresql+psycopg2://{PGUSER}:{PGPASS}@{PGHOST}:{PGPORT}/{PGDB}"
    return create_engine(DATABASE_URL, future=True, pool_pre_ping=True)

def create_conversation(engine: Engine, title: str, system_prompt: str) -> int:
    with engine.begin() as conn:
        res = conn.execute(text("INSERT INTO conversations(title, system_prompt) VALUES (:t, :s) RETURNING id"),
                           {"t": title, "s": system_prompt})
        return res.scalar_one()

def list_conversations(engine: Engine):
    with engine.begin() as conn:
        res = conn.execute(text("SELECT id, title, created_at FROM conversations ORDER BY created_at DESC"))
        cols = res.keys()
        return [dict(zip(cols, row)) for row in res.fetchall()]

def get_system_prompt(engine: Engine, conversation_id: int) -> Optional[str]:
    with engine.begin() as conn:
        return conn.execute(text("SELECT system_prompt FROM conversations WHERE id = :cid"),
                            {"cid": conversation_id}).scalar_one_or_none()

def add_message(engine: Engine, conversation_id: int, role: str, content: str) -> int:
    with engine.begin() as conn:
        res = conn.execute(text("INSERT INTO messages(conversation_id, role, content) VALUES (:cid, :r, :c) RETURNING id"),
                           {"cid": conversation_id, "r": role, "c": content})
        return res.scalar_one()

def fetch_messages(engine: Engine, conversation_id: int, limit: int = 50):
    with engine.begin() as conn:
        res = conn.execute(text("SELECT id, role, content, created_at FROM messages WHERE conversation_id = :cid ORDER BY created_at ASC LIMIT :lim"),
                           {"cid": conversation_id, "lim": limit})
        cols = res.keys()
        return [dict(zip(cols, row)) for row in res.fetchall()]

def delete_conversation(engine: Engine, conversation_id: int):
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM conversations WHERE id = :cid"), {"cid": conversation_id})
