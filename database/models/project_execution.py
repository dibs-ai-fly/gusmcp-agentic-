"""
Xgus MCP Orchestrator - Project Execution Model
Model untuk tracking eksekusi proyek
"""

from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime

from database.connection import Base

class ProjectExecution(Base):
    __tablename__ = "project_executions"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Project Reference
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    
    # Execution Info
    pid = Column(Integer, nullable=True)  # Process ID
    started_at = Column(DateTime(timezone=True), nullable=False)
    ended_at = Column(DateTime(timezone=True), nullable=True)
    duration_seconds = Column(Float, nullable=True)
    
    # Status
    is_success = Column(Boolean, nullable=True)  # None = running, True/False = done
    exit_code = Column(Integer, nullable=True)
    
    # Output
    stdout = Column(Text, nullable=True)
    stderr = Column(Text, nullable=True)
    error_message = Column(Text, nullable=True)
    
    # Relationships
    project = relationship("Project", back_populates="executions")
    logs = relationship("ProjectLog", back_populates="execution", cascade="all, delete-orphan")
    
    def mark_completed(self, success: bool, exit_code: int = 0, error_msg: str = None):
        """Mark execution as completed"""
        self.ended_at = datetime.utcnow()
        self.is_success = success
        self.exit_code = exit_code
        self.error_message = error_msg
        if self.started_at:
            self.duration_seconds = (self.ended_at - self.started_at).total_seconds()
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "id": self.id,
            "pid": self.pid,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "ended_at": self.ended_at.isoformat() if self.ended_at else None,
            "duration_seconds": self.duration_seconds,
            "is_success": self.is_success,
            "exit_code": self.exit_code,
            "error_message": self.error_message
        }
    
    def __repr__(self):
        status = "running" if self.is_success is None else ("success" if self.is_success else "failed")
        return f"<ProjectExecution(id={self.id}, status={status})>"

