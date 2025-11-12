"""
Xgus MCP Orchestrator - Base Agent Class
Class dasar untuk semua agent dalam sistem
"""

import logging
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from datetime import datetime

from core.mcp_context import MCPContextManager
from database.models import AgentType, MessageType
from core.mcp_protocol import MCPRequest, MCPResponse, MCPStatus

logger = logging.getLogger(__name__)

class BaseAgent(ABC):
    """
    Base class untuk semua agent
    Menyediakan fungsi dasar komunikasi via MCP
    """
    
    def __init__(self, agent_type: AgentType, user_id: int, project_id: Optional[int] = None):
        self.agent_type = agent_type
        self.user_id = user_id
        self.project_id = project_id
        self.mcp = MCPContextManager(user_id=user_id, project_id=project_id)
        self.logger = logging.getLogger(f"Agent.{agent_type.value}")
    
    @abstractmethod
    def process_request(self, request: MCPRequest) -> MCPResponse:
        """
        Process request dari agent lain
        Harus diimplementasikan oleh setiap agent
        """
        pass
    
    def send_to_agent(
        self,
        to_agent: AgentType,
        message: str,
        message_type: MessageType = MessageType.REQUEST,
        metadata: Optional[Dict[str, Any]] = None
    ) -> int:
        """Kirim pesan ke agent lain"""
        context_id = self.mcp.send_message(
            from_agent=self.agent_type,
            to_agent=to_agent,
            message=message,
            message_type=message_type,
            metadata=metadata
        )
        self.logger.info(f"📤 Sent to {to_agent.value}: {message[:50]}...")
        return context_id
    
    def get_pending_messages(self, limit: int = 10):
        """Ambil pesan pending untuk agent ini"""
        messages = self.mcp.get_pending_messages(
            for_agent=self.agent_type,
            limit=limit
        )
        return messages
    
    def mark_message_processed(self, context_id: int):
        """Mark message sebagai processed"""
        self.mcp.mark_processed(context_id)
    
    def log_action(self, action: str, details: str = ""):
        """Log action dari agent"""
        self.logger.info(f"[{self.agent_type.value}] {action}: {details}")
    
    def log_error(self, error: str, details: str = ""):
        """Log error dari agent"""
        self.logger.error(f"[{self.agent_type.value}] ERROR - {error}: {details}")
    
    def get_conversation_history(self):
        """Get conversation history untuk agent ini"""
        return self.mcp.get_conversation_history(agent_type=self.agent_type)

__all__ = ['BaseAgent']
