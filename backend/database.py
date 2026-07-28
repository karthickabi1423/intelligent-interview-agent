"""
Database Setup — SQLAlchemy + PostgreSQL
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from config import settings

# ── Engine ────────────────────────────────────────────────────────────────────
engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,          # verify connection health before each use
    pool_size=5,
    max_overflow=10,
)

# ── Session factory ───────────────────────────────────────────────────────────
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# ── Base class for ORM models ─────────────────────────────────────────────────
Base = declarative_base()


# ── Dependency (used in FastAPI routers) ──────────────────────────────────────
def get_db():
    """Yield a DB session and guarantee cleanup."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ── Table creation ────────────────────────────────────────────────────────────
def create_tables():
    """Create all tables defined via ORM models."""
    # Import models so Base.metadata is populated before create_all
    from models.session import InterviewSession  # noqa: F401
    Base.metadata.create_all(bind=engine)
