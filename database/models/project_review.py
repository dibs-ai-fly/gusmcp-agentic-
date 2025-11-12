"""
Xgus MCP Orchestrator - Project Review Model
Model untuk menyimpan hasil review dari Agent Reviewer
"""

from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from database.connection import Base

class ProjectReview(Base):
    __tablename__ = "project_reviews"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Project Reference
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    version = Column(Integer, nullable=False)  # Version yang direview
    
    # Review Result
    is_approved = Column(Boolean, default=False)
    review_summary = Column(Text, nullable=True)
    
    # Issues Found
    issues = Column(JSON, nullable=True)  # List of issues: [{"type": "bug", "line": 10, "message": "..."}]
    suggestions = Column(JSON, nullable=True)  # List of suggestions
    
    # Reviewer Info
    reviewed_by = Column(String(50), default="agent_reviewer")
    
    # Timestamp
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    project = relationship("Project", back_populates="reviews")
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            "id": self.id,
            "version": self.version,
            "is_approved": self.is_approved,
            "review_summary": self.review_summary,
            "issues": self.issues,
            "suggestions": self.suggestions,
            "reviewed_by": self.reviewed_by,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f"<ProjectReview(project_id={self.project_id}, approved={self.is_approved})>"

