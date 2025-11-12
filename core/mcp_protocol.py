"""
Xgus MCP Orchestrator - MCP Protocol Base
Definisi protokol dasar untuk komunikasi agent
"""

from enum import Enum
from typing import Dict, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime

class MCPCommand(Enum):
    """Command types dalam MCP protocol"""
    # Project Commands
    CREATE_PROJECT = "create_project"
    UPDATE_PROJECT = "update_project"
    DELETE_PROJECT = "delete_project"
    RUN_PROJECT = "run_project"
    STOP_PROJECT = "stop_project"
    
    # Code Commands
    GENERATE_CODE = "generate_code"
    REVIEW_CODE = "review_code"
    FIX_CODE = "fix_code"
    
    # System Commands
    GET_STATUS = "get_status"
    GET_LOGS = "get_logs"
    CLEAR_CONTEXT = "clear_context"

class MCPStatus(Enum):
    """Status response dalam MCP"""
    SUCCESS = "success"
    PENDING = "pending"
    ERROR = "error"
    PROCESSING = "processing"

@dataclass
class MCPRequest:
    """Request structure untuk MCP protocol"""
    command: MCPCommand
    parameters: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.utcnow
().isoformat())
    request_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "request_id": self.request_id,
            "command": self.command.value,
            "parameters": self.parameters,
            "metadata": self.metadata,
            "timestamp": self.timestamp
        }

@dataclass
class MCPResponse:
    """Response structure untuk MCP protocol"""
    request_id: str
    status: MCPStatus
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "request_id": self.request_id,
            "status": self.status.value,
            "data": self.data,
            "error": self.error,
            "metadata": self.metadata,
            "timestamp": self.timestamp
        }
    
    @classmethod
    def success(cls, request_id: str, data: Dict[str, Any], metadata: Dict = None):
        """Create success response"""
        return cls(
            request_id=request_id,
            status=MCPStatus.SUCCESS,
            data=data,
            metadata=metadata or {}
        )
    
    @classmethod
    def error(cls, request_id: str, error_message: str, metadata: Dict = None):
        """Create error response"""
        return cls(
            request_id=request_id,
            status=MCPStatus.ERROR,
            error=error_message,
            metadata=metadata or {}
        )
    
    @classmethod
    def pending(cls, request_id: str, data: Dict[str, Any] = None, metadata: Dict = None):
        """Create pending response"""
        return cls(
            request_id=request_id,
            status=MCPStatus.PENDING,
            data=data,
            metadata=metadata or {}
        )

import uuid

__all__ = ['MCPCommand', 'MCPStatus', 'MCPRequest', 'MCPResponse']
