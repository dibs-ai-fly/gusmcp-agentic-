"""
Xgus MCP Orchestrator - Project Model
Model untuk manajemen proyek user
"""

from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, Enum, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
import enum

from database.connection import Base

class ProjectStatus(enum.Enum):
    """Status proyek"""
    DRAFT = "draft"
    BUILDING = "building"
    REVIEWING = "reviewing"
    READY = "ready"
    RUNNING = "running"
    STOPPED = "stopped"
    ERROR = "error"
    ARCHIVED = "archived"

class Project(Base):
    __tablename__ = "projects"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Project Identity
    project_id = Column(String(50), unique=True, nullable=False, index=True)  # e.g., "video_gen_001"
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    
    # Owner
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Project Status
    status = Column(Enum(ProjectStatus), default=ProjectStatus.DRAFT, nullable=False)
    version = Column(Integer, default=1)
    
    # Code & Configuration
    code_content = Column(Text, nullable=True)  # Kode Python lengkap
    dependencies = Column(JSON, nullable=True)  # List dependencies: ["moviepy==1.0.3", ...]
    entry_point = Column(String(100), default="main.py")  # File entry point
    
    # File Path
    project_path = Column(String(500), nullable=True)  # Path di storage
    
    # Execution Info
    last_run_at = Column(DateTime(timezone=True), nullable=True)
    run_count = Column(Integer, default=0)
    success_count = Column(Integer, default=0)
    error_count = Column(Integer, default=0)
    
    # Metadata
    tags = Column(JSON, nullable=True)  # ["video", "automation", ...]
    is_public = Column(Boolean, default=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    owner = relationship("User", back_populates="projects")
    logs = relationship("ProjectLog", back_populates="project", cascade="all, delete-orphan")
    reviews = relationship("ProjectReview", back_populates="project", cascade="all, delete-orphan")
    executions = relationship("ProjectExecution", back_populates="project", cascade="all, delete-orphan")
    
    def update_status(self, new_status: ProjectStatus):
        """Update project status"""
        self.status = new_status
        self.updated_at = datetime.utcnow()
    
    def increment_version(self):
        """Increment version number"""
        self.version += 1
        self.updated_at = datetime.utcnow()
    
    def record_run(self, success: bool = True):
        """Record execution"""
        self.run_count += 1
        if success:
            self.success_count += 1
        else:
            self.error_count += 1
        self.last_run_at = datetime.utcnow()
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "id": self.id,
            "project_id": self.project_id,
            "name": self.name,
            "description": self.description,
            "status": self.status.value,
            "version": self.version,
            "dependencies": self.dependencies,
            "entry_point": self.entry_point,
            "run_count": self.run_count,
            "success_count": self.success_count,
            "error_count": self.error_count,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "last_run_at": self.last_run_at.isoformat() if self.last_run_at else None
        }
    
    def __repr__(self):
        return f"<Project(id={self.project_id}, name='{self.name}', status={self.status.value})>"

