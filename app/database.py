from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from app.config import settings

def get_engine():
    try:
        engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)
        # Test connection
        connection = engine.connect()
        connection.close()
        return engine
    except Exception as e:
        print(f"[Database Warning] Could not connect to MySQL at {settings.DATABASE_URL}: {e}")
        if settings.USE_SQLITE_FALLBACK:
            print(f"[Database Info] Using SQLite fallback at {settings.SQLITE_DB_PATH}")
            sqlite_url = f"sqlite:///{settings.SQLITE_DB_PATH}"
            return create_engine(sqlite_url, connect_args={"check_same_thread": False})
        raise e

engine = get_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()