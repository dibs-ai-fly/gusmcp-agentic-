"""
Xgus MCP Orchestrator - Background Agent Processor
Processes pending messages antar agent secara otomatis
"""

import time
import logging
import threading
from typing import Dict, Optional
import json

from database.models import AgentType, MessageType
from database.connection import get_db
from database.models import AgentContext

logger = logging.getLogger(__name__)

class AgentProcessor:
    """
    Background processor untuk memproses pesan antar agent
    Runs as daemon thread
    """
    
    def __init__(self):
        self.is_running = False
        self.thread: Optional[threading.Thread] = None
        self.check_interval = 3  # Check setiap 3 detik
        
    def start(self):
        """Start background processor"""
        if self.is_running:
            logger.warning("Processor already running")
            return
        
        self.is_running = True
        self.thread = threading.Thread(target=self._process_loop, daemon=True)
        self.thread.start()
        logger.info("🤖 Agent Processor started")
    
    def stop(self):
        """Stop background processor"""
        self.is_running = False
        if self.thread:
            self.thread.join(timeout=5)
        logger.info("🛑 Agent Processor stopped")
    
    def _process_loop(self):
        """Main processing loop"""
        while self.is_running:
            try:
                self._process_pending_messages()
                time.sleep(self.check_interval)
            except Exception as e:
                logger.error(f"Error in processor loop: {e}")
                time.sleep(10)
    
    def _process_pending_messages(self):
        """Process all pending messages"""
        pending_ids = []
        
        try:
            with get_db() as db:
                pending = db.query(
                    AgentContext.id, 
                    AgentContext.from_agent, 
                    AgentContext.to_agent, 
                    AgentContext.message,
                    AgentContext.user_id, 
                    AgentContext.project_id
                ).filter(
                    AgentContext.is_processed == False
                ).order_by(AgentContext.created_at).limit(10).all()
                
                if not pending:
                    return
                
                pending_ids = [
                    {
                        'id': p.id,
                        'from_agent': p.from_agent,
                        'to_agent': p.to_agent,
                        'message': p.message,
                        'user_id': p.user_id,
                        'project_id': p.project_id
                    }
                    for p in pending
                ]
        except Exception as e:
            logger.error(f"Error fetching pending messages: {e}")
            return
        
        if not pending_ids:
            return
        
        logger.info(f"📬 Processing {len(pending_ids)} pending messages")
        
        for message_data in pending_ids:
            try:
                self._process_message_data(message_data)
                
                with get_db() as db:
                    msg = db.query(AgentContext).filter(
                        AgentContext.id == message_data['id']
                    ).first()
                    if msg:
                        msg.mark_processed()
                        db.flush()
                
            except Exception as e:
                logger.error(f"Error processing message {message_data['id']}: {e}")
    
    def _process_message_data(self, message_data: Dict):
        """Process single message"""
        from_agent = message_data['from_agent']
        to_agent = message_data['to_agent']
        content = message_data['message']
        user_id = message_data['user_id']
        project_id = message_data['project_id']
        
        logger.info(f"📨 {from_agent.value} → {to_agent.value}")
        
        try:
            data = json.loads(content)
            
            if to_agent == AgentType.REVIEWER:
                self._handle_reviewer_message(data, user_id, project_id)
            elif to_agent == AgentType.CODER:
                self._handle_coder_message(data, user_id, project_id)
            elif to_agent == AgentType.RUNNER:
                self._handle_runner_message(data, user_id, project_id)
            elif to_agent == AgentType.ADMIN:
                self._handle_admin_message(data, user_id, project_id)
                
        except json.JSONDecodeError:
            logger.error(f"Invalid JSON in message")
        except Exception as e:
            logger.error(f"Error handling message: {e}")
    
    def _handle_reviewer_message(self, data: Dict, user_id: int, project_id: Optional[int]):
        """Handle message to Reviewer"""
        from agents.reviewer.agent_reviewer import AgentReviewer
        
        proj_id = data.get('project_id')
        if not proj_id:
            return
        
        reviewer = AgentReviewer(user_id=user_id, project_id=project_id)
        
        if data.get('action') == 'review_code':
            result = reviewer.review_code(proj_id, is_fix=data.get('is_fix', False))
            logger.info(f"✅ Review: {result['status']}")
        elif data.get('action') == 'review_runtime_error':
            result = reviewer.review_runtime_error(
                proj_id, 
                data.get('error_message', ''),
                data.get('error_message', '')
            )
            logger.info(f"✅ Runtime review: {result['status']}")
    
    def _handle_coder_message(self, data: Dict, user_id: int, project_id: Optional[int]):
        """Handle message to Coder"""
        from agents.coder.agent_coder import AgentCoder
        
        proj_id = data.get('project_id')
        if not proj_id:
            return
        
        coder = AgentCoder(user_id=user_id, project_id=project_id)
        
        if data.get('action') == 'fix_code':
            result = coder.fix_code(
                proj_id, 
                data.get('issues', []), 
                data.get('error_message')
            )
            logger.info(f"✅ Fix: {result['status']}")
        elif data.get('action') == 'upgrade_code':
            # Handle upgrade request
            result = coder.upgrade_code(
                proj_id,
                data.get('upgrade_description', ''),
                data.get('current_version', 1)
            )
            logger.info(f"✅ Upgrade: {result['status']}")
    
    def _handle_runner_message(self, data: Dict, user_id: int, project_id: Optional[int]):
        """Handle message to Runner"""
        from agents.runner.agent_runner import AgentRunner
        
        proj_id = data.get('project_id')
        if not proj_id:
            return
        
        runner = AgentRunner(user_id=user_id, project_id=project_id)
        
        if data.get('action') == 'prepare_execution':
            result = runner.prepare_execution(proj_id)
            logger.info(f"✅ Prepared: {result['status']}")
    
    def _handle_admin_message(self, data: Dict, user_id: int, project_id: Optional[int]):
        """Handle message to Admin"""
        from agents.admin.agent_admin import AgentAdmin
        
        proj_id = data.get('project_id')
        if not proj_id:
            return
        
        admin = AgentAdmin(user_id=user_id, project_id=project_id)
        
        if data.get('action') == 'run_project':
            result = admin.execute_project(proj_id)
            logger.info(f"✅ Executed: {result['status']}")
        elif data.get('action') == 'upgrade_project':
            result = admin.upgrade_project(
                proj_id, 
                data.get('upgrade_description', '')
            )
            logger.info(f"✅ Upgrade request: {result['status']}")

# Global processor instance
_processor_instance: Optional[AgentProcessor] = None

def get_processor() -> AgentProcessor:
    """Get global processor instance"""
    global _processor_instance
    if _processor_instance is None:
        _processor_instance = AgentProcessor()
    return _processor_instance

def start_processor():
    """Start global processor"""
    processor = get_processor()
    if not processor.is_running:
        processor.start()

def stop_processor():
    """Stop global processor"""
    processor = get_processor()
    processor.stop()

__all__ = ['AgentProcessor', 'get_processor', 'start_processor', 'stop_processor']
