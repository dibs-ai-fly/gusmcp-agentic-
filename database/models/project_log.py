"""
Xgus MCP Orchestrator - Project Log Model
Model untuk menyimpan log eksekusi proyek
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum

from database.connection import Base

class LogLevel(enum.Enum):
    """Level logging"""
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"

class ProjectLog(Base):
    __tablename__ = "project_logs"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Project Reference
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    
    # Log Info
    level = Column(Enum(LogLevel), default=LogLevel.INFO, nullable=False)
    message = Column(Text, nullable=False)
    source = Column(String(50), nullable=True)  # e.g., "agent_runner", "main.py"
    
    # Execution Context
    execution_id = Column(Integer, ForeignKey("project_executions.id"), nullable=True)
    
    # Timestamp
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    project = relationship("Project", back_populates="logs")
    execution = relationship("ProjectExecution", back_populates="logs")
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "id": self.id,
            "level": self.level.value,
            "message": self.message,
            "source": self.source,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f"<ProjectLog(level={self.level.value}, source='{self.source}')>"

