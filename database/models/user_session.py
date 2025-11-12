"""
Xgus MCP Orchestrator - User Session Model
Model untuk tracking session user dengan MCP context
"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime, timedelta

from database.connection import Base

class UserSession(Base):
    __tablename__ = "user_sessions"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Session Identity
    session_id = Column(String(100), unique=True, nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Session Status
    is_active = Column(Boolean, default=True)
    
    # Timestamps
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    last_activity_at = Column(DateTime(timezone=True), server_default=func.now())
    ended_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="sessions")
    
    def update_activity(self):
        """Update last activity timestamp"""
        self.last_activity_at = datetime.utcnow()
    
    def end_session(self):
        """End session"""
        self.is_active = False
        self.ended_at = datetime.utcnow()
    
    def is_expired(self, timeout_hours: int = 24) -> bool:
        """Check if session is expired"""
        if not self.is_active:
            return True
        expiry_time = self.last_activity_at + timedelta(hours=timeout_hours)
        return datetime.utcnow() > expiry_time
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "id": self.id,
            "session_id": self.session_id,
            "is_active": self.is_active,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "last_activity_at": self.last_activity_at.isoformat() if self.last_activity_at else None,
            "ended_at": self.ended_at.isoformat() if self.ended_at else None
        }
    
    def __repr__(self):
        return f"<UserSession(session_id='{self.session_id}', active={self.is_active})>"

