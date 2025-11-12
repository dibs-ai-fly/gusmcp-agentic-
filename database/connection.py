"""
Xgus MCP Orchestrator - Database Connection Manager
Mengelola koneksi database dan session management
"""

from sqlalchemy import create_engine, event
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, scoped_session
from contextlib import contextmanager
import logging

from config.settings import DATABASE_URL, DATABASE_ECHO

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create engine
engine = create_engine(
    DATABASE_URL,
    echo=DATABASE_ECHO,
    pool_pre_ping=True,
    pool_recycle=3600,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)

# SQLite optimization
if "sqlite" in DATABASE_URL:
    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_conn, connection_record):
        cursor = dbapi_conn.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.close()

# Session factory
SessionLocal = sessionmaker(
    autocommit=False, 
    autoflush=False, 
    bind=engine,
    expire_on_commit=False  # ✅ IMPORTANT: Prevent detached instances
)
SessionScoped = scoped_session(SessionLocal)

# Base class untuk semua models
Base = declarative_base()

# Context manager untuk session
@contextmanager
def get_db():
    """
    Context manager untuk database session
    Otomatis commit atau rollback
    """
    db = SessionScoped()
    try:
        yield db
        db.commit()
    except Exception as e:
        db.rollback()
        logger.error(f"Database error: {e}")
        raise
    finally:
        db.close()

def init_database():
    """Initialize database - create all tables"""
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("✅ Database initialized successfully")
    except Exception as e:
        logger.error(f"❌ Database initialization failed: {e}")
        raise

def drop_database():
    """Drop all tables - USE WITH CAUTION!"""
    try:
        Base.metadata.drop_all(bind=engine)
        logger.warning("⚠️  All tables dropped")
    except Exception as e:
        logger.error(f"❌ Failed to drop tables: {e}")
        raise

__all__ = ['engine', 'SessionLocal', 'SessionScoped', 'Base', 'get_db', 'init_database', 'drop_database']
