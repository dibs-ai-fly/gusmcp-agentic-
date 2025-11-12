"""
Xgus MCP Orchestrator - MCP Context Manager
Mengelola konteks komunikasi antar agent menggunakan Model Context Protocol
"""

import uuid
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime

from database.connection import get_db
from database.models import AgentContext, AgentType, MessageType

logger = logging.getLogger(__name__)

class MCPContextManager:
    """
    Manager untuk mengelola konteks MCP antar agent
    Memastikan komunikasi terstruktur dan traceable
    """
    
    def __init__(self, user_id: int, project_id: Optional[int] = None):
        self.user_id = user_id
        self.project_id = project_id
        self.session_id = str(uuid.uuid4())
        self.context_history: List[Dict] = []
    
    def send_message(
        self,
        from_agent: AgentType,
        to_agent: AgentType,
        message: str,
        message_type: MessageType = MessageType.REQUEST,
        metadata: Optional[Dict[str, Any]] = None
    ) -> int:
        """
        Kirim pesan dari satu agent ke agent lain
        Returns: context_id
        """
        with get_db() as db:
            context = AgentContext(
                session_id=self.session_id,
                user_id=self.user_id,
                project_id=self.project_id,
                from_agent=from_agent,
                to_agent=to_agent,
                message_type=message_type,
                message=message,
                context_metadata=metadata or {}  # ✅ UPDATED: gunakan context_metadata
            )
            db.add(context)
            db.flush()
            
            context_id = context.id
            
            # Simpan ke history lokal
            self.context_history.append({
                "id": context_id,
                "from": from_agent.value,
                "to": to_agent.value,
                "message": message,
                "timestamp": datetime.utcnow().isoformat()
            })
            
            logger.info(f"📨 MCP: {from_agent.value} → {to_agent.value}")
            return context_id
    
    def get_pending_messages(
        self,
        for_agent: AgentType,
        limit: int = 10
    ) -> List[AgentContext]:
        """
        Ambil pesan pending untuk agent tertentu
        """
        with get_db() as db:
            messages = db.query(AgentContext).filter(
                AgentContext.session_id == self.session_id,
                AgentContext.to_agent == for_agent,
                AgentContext.is_processed == False
            ).order_by(AgentContext.created_at).limit(limit).all()
            
            return messages
    
    def mark_processed(self, context_id: int):
        """Mark message sebagai processed"""
        with get_db() as db:
            context = db.query(AgentContext).filter(
                AgentContext.id == context_id
            ).first()
            
            if context:
                context.mark_processed()
                logger.info(f"✅ Message {context_id} marked as processed")
    
    def get_conversation_history(
        self,
        agent_type: Optional[AgentType] = None
    ) -> List[Dict]:
        """
        Ambil history percakapan
        Jika agent_type specified, filter untuk agent tersebut
        """
        with get_db() as db:
            query = db.query(AgentContext).filter(
                AgentContext.session_id == self.session_id
            )
            
            if agent_type:
                query = query.filter(
                    (AgentContext.from_agent == agent_type) |
                    (AgentContext.to_agent == agent_type)
                )
            
            contexts = query.order_by(AgentContext.created_at).all()
            return [ctx.to_dict() for ctx in contexts]
    
    def get_latest_message(
        self,
        from_agent: AgentType,
        to_agent: AgentType
    ) -> Optional[AgentContext]:
        """Ambil pesan terakhir antara dua agent"""
        with get_db() as db:
            context = db.query(AgentContext).filter(
                AgentContext.session_id == self.session_id,
                AgentContext.from_agent == from_agent,
                AgentContext.to_agent == to_agent
            ).order_by(AgentContext.created_at.desc()).first()
            
            return context
    
    def clear_session(self):
        """Clear semua context untuk session ini"""
        with get_db() as db:
            db.query(AgentContext).filter(
                AgentContext.session_id == self.session_id
            ).delete()
            
            self.context_history.clear()
            logger.info(f"🧹 Session {self.session_id} cleared")
    
    def get_session_summary(self) -> Dict[str, Any]:
        """Get summary of current session"""
        with get_db() as db:
            total_messages = db.query(AgentContext).filter(
                AgentContext.session_id == self.session_id
            ).count()
            
            processed = db.query(AgentContext).filter(
                AgentContext.session_id == self.session_id,
                AgentContext.is_processed == True
            ).count()
            
            return {
                "session_id": self.session_id,
                "user_id": self.user_id,
                "project_id": self.project_id,
                "total_messages": total_messages,
                "processed_messages": processed,
                "pending_messages": total_messages - processed
            }

__all__ = ['MCPContextManager']
