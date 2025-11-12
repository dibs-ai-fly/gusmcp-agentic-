"""
Xgus MCP Orchestrator - Agent Orchestrator
Central coordinator untuk semua agent
"""

import logging
import time
from typing import Dict, Any, Optional

from agents.dialog.agent_dialog import AgentDialog
from agents.coder.agent_coder import AgentCoder
from agents.reviewer.agent_reviewer import AgentReviewer
from agents.runner.agent_runner import AgentRunner
from agents.admin.agent_admin import AgentAdmin
from database.models import AgentType

logger = logging.getLogger(__name__)

class AgentOrchestrator:
    """
    Central orchestrator untuk koordinasi semua agent
    Provides high-level interface untuk user
    """
    
    def __init__(self, user_id: int):
        self.user_id = user_id
        
        # Initialize all agents
        self.dialog = AgentDialog(user_id=user_id)
        self.coder = AgentCoder(user_id=user_id)
        self.reviewer = AgentReviewer(user_id=user_id)
        self.runner = AgentRunner(user_id=user_id)
        self.admin = AgentAdmin(user_id=user_id)
        
        self.agents = {
            AgentType.DIALOG: self.dialog,
            AgentType.CODER: self.coder,
            AgentType.REVIEWER: self.reviewer,
            AgentType.RUNNER: self.runner,
            AgentType.ADMIN: self.admin
        }
        
        logger.info(f"AgentOrchestrator initialized for user {user_id}")
    
    # ============ User-facing methods ============
    
    def chat(self, message: str) -> Dict[str, Any]:
        """
        Main chat interface - route through Dialog agent
        """
        return self.dialog.chat(message)
    
    def create_project(
        self,
        project_type: str,
        description: str,
        auto_generate: bool = True
    ) -> Dict[str, Any]:
        """
        Create new project workflow
        """
        logger.info(f"Creating project: {project_type}")
        
        # Step 1: Dialog creates project metadata
        intent = {
            "type": "create_project",
            "project_type": project_type,
            "description": description
        }
        result = self.dialog._handle_project_creation(intent)
        
        if result['status'] != 'success':
            return result
        
        project_id = result['data']['project_id']
        dependencies = result['data']['dependencies']
        
        # Step 2: Auto-generate code if requested
        if auto_generate:
            code_result = self.coder.generate_code(
                project_id=project_id,
                project_type=project_type,
                description=description,
                dependencies=dependencies
            )
            
            if code_result['status'] == 'success':
                # ✅ Note: Background processor akan melanjutkan workflow
                return {
                    "status": "success",
                    "message": f"✅ Project {project_id} created and code generated!\n\n⏳ Code is being reviewed automatically by background processor...",
                    "data": {
                        "project_id": project_id,
                        "dependencies": dependencies,
                        "code_generated": True,
                        "next_step": "Check project status in a few seconds"
                    }
                }
            else:
                return code_result
        
        return result
    
    def generate_code(self, project_id: str) -> Dict[str, Any]:
        """
        Manually trigger code generation for project
        """
        from database.db_utils import get_project_by_project_id
        
        project = get_project_by_project_id(project_id)
        if not project:
            return {"status": "error", "message": "Project not found"}
        
        return self.coder.generate_code(
            project_id=project_id,
            project_type=project.get('name', 'general'),
            description=project.get('description', ''),
            dependencies=project.get('dependencies', [])
        )
    
    def review_code(self, project_id: str) -> Dict[str, Any]:
        """
        Manually trigger code review
        """
        return self.reviewer.review_code(project_id)
    
    def run_project(self, project_id: str) -> Dict[str, Any]:
        """
        Execute project via Admin agent
        """
        return self.admin.execute_project(project_id)
    
    def stop_project(self, project_id: str) -> Dict[str, Any]:
        """
        Stop running project
        """
        return self.admin.stop_project(project_id)
    
    def restart_project(self, project_id: str) -> Dict[str, Any]:
        """
        Restart project
        """
        return self.admin.restart_project(project_id)
    
    def get_project_info(self, project_id: str) -> Dict[str, Any]:
        """
        Get detailed project information
        """
        return self.admin.get_project_info(project_id)
    
    def list_projects(self, status_filter: Optional[str] = None) -> Dict[str, Any]:
        """
        List user projects
        """
        return self.admin.list_user_projects(status_filter)
    
    def get_project_logs(self, project_id: str, limit: int = 50) -> Dict[str, Any]:
        """
        Get project logs
        """
        return self.admin.get_project_logs(project_id, limit)
    
    def get_project_output(
        self,
        project_id: str,
        execution_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Get project execution output
        """
        return self.admin.get_project_output(project_id, execution_id)
    
    def get_system_status(self) -> Dict[str, Any]:
        """
        Get system status
        """
        return self.admin.get_system_status()
    
    # ============ Workflow methods ============
    
    def full_project_workflow(
        self,
        project_type: str,
        description: str
    ) -> Dict[str, Any]:
        """
        Complete workflow: Create → Code → Review → Ready
        """
        logger.info(f"Starting full workflow for {project_type}")
        
        # Step 1: Create project
        create_result = self.create_project(
            project_type=project_type,
            description=description,
            auto_generate=True
        )
        
        if create_result['status'] != 'success':
            return create_result
        
        project_id = create_result['data']['project_id']
        
        # Workflow is automatic after code generation:
        # Coder → Reviewer → (fix if needed) → Runner (ready)
        # Background processor handles this
        
        return {
            "status": "success",
            "message": f"✅ Full workflow initiated for {project_id}",
            "data": {
                "project_id": project_id,
                "workflow": "create → code → review → ready",
                "note": "Background processor is handling the workflow"
            }
        }
    
    def get_agent_by_type(self, agent_type: AgentType):
        """Get agent instance by type"""
        return self.agents.get(agent_type)

__all__ = ['AgentOrchestrator']
