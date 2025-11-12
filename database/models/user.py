"""
Xgus MCP Orchestrator - User Model
Model untuk manajemen user dan autentikasi
"""

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
import hashlib
import secrets

from database.connection import Base

class User(Base):
    __tablename__ = "users"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # User Information
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    full_name = Column(String(100), nullable=True)
    
    # Authentication (Password TIDAK disimpan plain text - HANYA HASH)
    password_hash = Column(String(128), nullable=False)
    
    # API Keys
    openrouter_key = Column(String(200), nullable=True)
    zai_key = Column(String(200), nullable=True)
    
    # User Status
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    
    # Session & Security
    api_token = Column(String(64), unique=True, nullable=True, index=True)
    last_login = Column(DateTime(timezone=True), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    projects = relationship("Project", back_populates="owner", cascade="all, delete-orphan")
    sessions = relationship("UserSession", back_populates="user", cascade="all, delete-orphan")
    
    def set_password(self, password: str):
        """Hash password dengan SHA-256"""
        # Tambahkan salt untuk keamanan lebih
        salt = "xgus_mcp_salt_2024"  # Static salt untuk consistency
        salted_password = f"{salt}{password}{salt}"
        self.password_hash = hashlib.sha256(salted_password.encode()).hexdigest()
    
    def check_password(self, password: str) -> bool:
        """Verify password"""
        salt = "xgus_mcp_salt_2024"
        salted_password = f"{salt}{password}{salt}"
        test_hash = hashlib.sha256(salted_password.encode()).hexdigest()
        return self.password_hash == test_hash
    
    def generate_api_token(self):
        """Generate unique API token untuk user"""
        self.api_token = secrets.token_urlsafe(32)
        return self.api_token
    
    def update_last_login(self):
        """Update last login timestamp"""
        self.last_login = datetime.utcnow()
    
    def to_dict(self):
        """Convert to dictionary (exclude sensitive data)"""
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "full_name": self.full_name,
            "is_active": self.is_active,
            "is_admin": self.is_admin,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "last_login": self.last_login.isoformat() if self.last_login else None
        }
    
    def __repr__(self):
        return f"<User(id={self.id}, username='{self.username}')>"
