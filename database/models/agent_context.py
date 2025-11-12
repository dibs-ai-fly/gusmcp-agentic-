"""
Xgus MCP Orchestrator - Agent Context Model
Model untuk menyimpan konteks komunikasi antar agent via MCP
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON, Enum, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
import enum

from database.connection import Base

class AgentType(enum.Enum):
    """Tipe agent dalam sistem"""
    DIALOG = "dialog"
    CODER = "coder"
    REVIEWER = "reviewer"
    RUNNER = "runner"
    ADMIN = "admin"

class MessageType(enum.Enum):
    """Tipe pesan dalam MCP"""
    REQUEST = "request"
    RESPONSE = "response"
    ERROR = "error"
    NOTIFICATION = "notification"

class AgentContext(Base):
    __tablename__ = "agent_contexts"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Session Info
    session_id = Column(String(100), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=True)
    
    # Agent Communication
    from_agent = Column(Enum(AgentType), nullable=False)
    to_agent = Column(Enum(AgentType), nullable=False)
    message_type = Column(Enum(MessageType), default=MessageType.REQUEST)
    
    # Message Content
    message = Column(Text, nullable=False)
    context_metadata = Column(JSON, nullable=True)  # ✅ GANTI dari 'metadata' ke 'context_metadata'
    
    # Status
    is_processed = Column(Boolean, default=False)
    processed_at = Column(DateTime(timezone=True), nullable=True)
    
    # Timestamp
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def mark_processed(self):
        """Mark message as processed"""
        self.is_processed = True
        self.processed_at = datetime.utcnow()
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "id": self.id,
            "session_id": self.session_id,
            "from_agent": self.from_agent.value,
            "to_agent": self.to_agent.value,
            "message_type": self.message_type.value,
            "message": self.message,
            "context_metadata": self.context_metadata,  # ✅ UPDATED
            "is_processed": self.is_processed,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f"<AgentContext(from={self.from_agent.value}, to={self.to_agent.value})>"

