"""
Xgus MCP Orchestrator - Database Initialization
Script untuk initialize database dan create tables
"""

import logging
import os
from database.connection import init_database, engine, Base
from database.models import (
    User,
    Project,
    AgentContext,
    ProjectLog,
    ProjectReview,
    ProjectExecution,
    UserSession,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def initialize():
    """Initialize database dengan semua tables"""
    try:
        logger.info("🔄 Initializing database...")

        # Import semua models agar metadata lengkap
        from database.models import __all__  # noqa

        # Create all tables
        Base.metadata.create_all(bind=engine)

        logger.info("✅ Database initialized successfully!")
        logger.info(f"📊 Tables created: {', '.join(Base.metadata.tables.keys())}")
        return True

    except Exception as e:
        logger.error(f"❌ Database initialization failed: {e}")
        return False


def create_admin_user():
    """Create default admin user (dibuat hanya jika belum ada)"""
    from database.connection import get_db

    try:
        with get_db() as db:
            existing = db.query(User).filter(User.username == "admin").first()
            if existing:
                logger.info("ℹ️  Admin user already exists")
                return

            admin_password = os.getenv("ADMIN_PASSWORD", "changeme123")

            admin = User(
                username="admin",
                email="admin@xgus.local",
                full_name="System Administrator",
                is_admin=True,
                is_active=True,
            )

            admin.set_password(admin_password)
            admin.generate_api_token()
            db.add(admin)
            db.commit()

            logger.info("✅ Default admin user created successfully!")
            logger.info("⚠️  IMPORTANT: Change the default password immediately!")
            logger.info("   Run: python reset_admin_password.py")

    except Exception as e:
        logger.error(f"❌ Failed to create admin user: {e}")
