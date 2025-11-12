"""
Xgus MCP Orchestrator - Database Initialization
Script untuk initialize database dan create tables
"""

import logging
from database.connection import init_database, engine, Base
from database.models import (
    User, Project, AgentContext, ProjectLog,
    ProjectReview, ProjectExecution, UserSession
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def initialize():
    """Initialize database dengan semua tables"""
    try:
        logger.info("🔄 Initializing database...")
        
        # Import semua models agar metadata lengkap
        from database.models import __all__
        
        # Create all tables
        Base.metadata.create_all(bind=engine)
        
        logger.info("✅ Database initialized successfully!")
        logger.info(f"📊 Tables created: {', '.join(Base.metadata.tables.keys())}")
        
        return True
    except Exception as e:
        logger.error(f"❌ Database initialization failed: {e}")
        return False

def create_admin_user():
    """Create default admin user untuk testing"""
    from database.connection import get_db
    
    try:
        with get_db() as db:
            # Cek apakah admin sudah ada
            existing = db.query(User).filter(User.username == "admin").first()
            if existing:
                logger.info("ℹ️  Admin user already exists")
                return
            
            # Create admin user
            admin = User(
                username="admin",
                email="admin@xgus.local",
                full_name="System Administrator",
                is_admin=True,
                is_active=True
            )
            admin.set_password("FeqxqA4UZYder17@n")  # Default password - HARUS DIGANTI!
            admin.generate_api_token()
            
            db.add(admin)
            db.commit()
            
            logger.info("✅ Admin user created!")
            logger.info("   Username: admin")
            logger.info("   Password: FeqxqA4UZYder17@n")
            logger.info("   ⚠️  CHANGE PASSWORD IMMEDIATELY!")
            
    except Exception as e:
        logger.error(f"❌ Failed to create admin user: {e}")

def reset_database():
    """CAUTION: Drop all tables and recreate"""
    from database.connection import drop_database
    
    response = input("⚠️  This will DELETE ALL DATA. Continue? (yes/no): ")
    if response.lower() != "yes":
        logger.info("Operation cancelled")
        return
    
    try:
        logger.warning("🗑️  Dropping all tables...")
        drop_database()
        
        logger.info("🔄 Recreating tables...")
        initialize()
        
        logger.info("✅ Database reset complete!")
    except Exception as e:
        logger.error(f"❌ Database reset failed: {e}")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "reset":
            reset_database()
        elif sys.argv[1] == "admin":
            create_admin_user()
    else:
        initialize()
        create_admin_user()
