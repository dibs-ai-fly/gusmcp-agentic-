"""
Xgus MCP Orchestrator - Agent Admin
System & project management dengan enhanced features
"""

import logging
import json
from typing import Dict, Any, Optional, List

from agents.base_agent import BaseAgent
from agents.runner.agent_runner import AgentRunner
from database.models import AgentType, MessageType, ProjectStatus
from core.mcp_protocol import MCPRequest, MCPResponse
from database.db_utils import (
    get_user_by_id, get_user_projects, get_project_by_project_id,
    get_project_stats, get_user_stats, get_project_logs,
    get_project_executions
)

logger = logging.getLogger(__name__)

class AgentAdmin(BaseAgent):
    """
    Agent Admin - System Manager (Enhanced)
    
    Responsibilities:
    - Show running project output with localhost port
    - Handle project upgrades
    - Route upgrade requests to Coder
    - Enhanced project monitoring
    """
    
    def __init__(self, user_id: int, project_id: Optional[int] = None):
        super().__init__(AgentType.ADMIN, user_id, project_id)
        # Don't create runner in __init__ to avoid issues
        self.runner = None
    
    def _get_runner(self):
        """Get or create runner instance"""
        if self.runner is None:
            self.runner = AgentRunner(user_id=self.user_id, project_id=self.project_id)
        return self.runner
    
    def process_request(self, request: MCPRequest) -> MCPResponse:
        """Process incoming request"""
        pass
    
    def execute_project(self, project_id: str) -> Dict[str, Any]:
        """Execute project - WITH OUTPUT INFO"""
        self.log_action("execute_project", f"Project: {project_id}")
        
        try:
            project = get_project_by_project_id(project_id)
            if not project:
                return {
                    "status": "error",
                    "message": f"❌ Project {project_id} not found"
                }
            
            # Get user_id from project if not set
            project_user_id = project.get('user_id')
            if not project_user_id:
                return {
                    "status": "error",
                    "message": "❌ Project has no owner"
                }
            
            # Verify ownership (use project's user_id for admin operations)
            if self.user_id != project_user_id:
                user = get_user_by_id(self.user_id)
                if not user or not user.get('is_admin', False):
                    return {
                        "status": "error",
                        "message": "❌ Unauthorized: You don't own this project"
                    }
            
            # Check status
            if project['status'] not in [ProjectStatus.READY.value, ProjectStatus.STOPPED.value]:
                return {
                    "status": "error",
                    "message": f"❌ Project not ready. Status: {project['status']}"
                }
            
            # Execute via runner
            runner = self._get_runner()
            result = runner.run_project(project_id)
            
            if result['status'] == 'success':
                # Enhanced output with localhost info
                access_info = self._get_project_access_info(project)
                
                output_message = f"""🚀 **Project {project_id} is now running*

📊 **Execution Info:**
• Execution ID: {result['data']['execution_id']}
• Status: Running

{self._format_access_info(access_info)}

💡 **Controls:**
• Stop: Use "Stop" button in Projects page
• Logs: Check "Logs" page for output
• Monitor: View in "Run Project" page
"""
                
                return {
                    "status": "success",
                    "message": output_message,
                    "data": {
                        **result['data'],
                        "access": access_info
                    }
                }
            else:
                return result
                
        except Exception as e:
            self.log_error("execute_failed", str(e))
            import traceback
            traceback.print_exc()
            return {
                "status": "error",
                "message": f"❌ Execution failed: {str(e)}"
            }
    
    def _get_project_access_info(self, project: Dict) -> Dict[str, Any]:
        """Get access information for project"""
        project_type = project.get('name', '').lower()
        project_id = project.get('project_id', '')
        
        # Detect project type and assign port
        if 'streamlit' in project_type or 'webapp' in project_type:
            return {
                "type": "web_app",
                "url": "http://localhost:8502",
                "port": 8502,
                "description": "Web application accessible via browser"
            }
        elif 'api' in project_type or 'server' in project_type:
            return {
                "type": "api",
                "url": "http://localhost:5000",
                "port": 5000,
                "description": "API endpoints available"
            }
        elif 'video' in project_type:
            return {
                "type": "file_output",
                "location": f"./projects/user_projects/{project_id}/output/",
                "description": "Video files saved to output directory"
            }
        elif 'scraper' in project_type:
            return {
                "type": "file_output",
                "location": f"./projects/user_projects/{project_id}/scraped_data.csv",
                "description": "Scraped data saved to CSV file"
            }
        else:
            return {
                "type": "console",
                "description": "Check logs for output"
            }
    
    def _format_access_info(self, access_info: Dict) -> str:
        """Format access info for display"""
        access_type = access_info.get('type')
        
        if access_type == 'web_app':
            return f"""🌐 **Access Information:**
• Type: Web Application
• URL: {access_info.get('url', 'N/A')}
• Port: {access_info.get('port', 'N/A')}
• Open browser and navigate to URL above
"""
        elif access_type == 'api':
            return f"""🔌 **Access Information:**
• Type: API Server
• URL: {access_info.get('url', 'N/A')}
• Port: {access_info.get('port', 'N/A')}
• Test with: curl {access_info.get('url', '')}/health
"""
        elif access_type == 'file_output':
            return f"""📁 **Output Information:**
• Type: File Output
• Location: {access_info.get('location', 'N/A')}
• Check directory for generated files
"""
        else:
            return f"""📟 **Output Information:**
• Type: Console Output
• Check "Logs" page for execution output
• View stdout/stderr in execution history
"""
    
    def upgrade_project(self, project_id: str, upgrade_description: str) -> Dict[str, Any]:
        """Handle project upgrade request"""
        self.log_action("upgrade_project", f"Project: {project_id}")
        
        try:
            project = get_project_by_project_id(project_id)
            if not project:
                return {"status": "error", "message": "Project not found"}
            
            # Send upgrade request to Coder
            self.send_to_agent(
                to_agent=AgentType.CODER,
                message=json.dumps({
                    "action": "upgrade_code",
                    "project_id": project_id,
                    "upgrade_description": upgrade_description,
                    "current_version": project.get('version', 1)
                }),
                message_type=MessageType.REQUEST
            )
            
            return {
                "status": "success",
                "message": f"""🔧 **Upgrade Request Sent*

Project: {project_id}
Current Version: v{project.get('version', 1)}

The Agent Coder will:
1. Analyze current code
2. Apply requested changes
3. Send to Reviewer for validation
4. Update project automatically

Check "Projects" page in 10-15 seconds!
"""
            }
            
        except Exception as e:
            self.log_error("upgrade_failed", str(e))
            return {"status": "error", "message": str(e)}
    
    def stop_project(self, project_id: str) -> Dict[str, Any]:
        """Stop running project"""
        self.log_action("stop_project", project_id)
        
        try:
            project = get_project_by_project_id(project_id)
            if not project:
                return {"status": "error", "message": "Project not found"}
            
            # Verify ownership
            if project.get('user_id') != self.user_id:
                user = get_user_by_id(self.user_id)
                if not user or not user.get('is_admin', False):
                    return {"status": "error", "message": "Unauthorized"}
            
            runner = self._get_runner()
            result = runner.stop_project(project_id)
            
            if result['status'] == 'success':
                return {
                    "status": "success",
                    "message": f"🛑 **Project {project_id} stopped*"
                }
            return result
            
        except Exception as e:
            self.log_error("stop_failed", str(e))
            return {"status": "error", "message": str(e)}
    
    def get_project_info(self, project_id: str) -> Dict[str, Any]:
        """Get detailed project information"""
        
        try:
            project = get_project_by_project_id(project_id)
            if not project:
                return {"status": "error", "message": "Project not found"}
            
            stats = get_project_stats(project['id'])
            logs = get_project_logs(project['id'], limit=20)
            executions = get_project_executions(project['id'], limit=10)
            
            runner = self._get_runner()
            running_status = runner.get_project_status(project_id)
            
            return {
                "status": "success",
                "data": {
                    "project": project,
                    "stats": stats,
                    "logs": logs,
                    "executions": executions,
                    "running_status": running_status
                }
            }
            
        except Exception as e:
            self.log_error("get_info_failed", str(e))
            return {"status": "error", "message": str(e)}
    
    def list_user_projects(self, status_filter: Optional[str] = None) -> Dict[str, Any]:
        """List all projects for current user"""
        
        try:
            status_enum = None
            if status_filter:
                try:
                    status_enum = ProjectStatus[status_filter.upper()]
                except KeyError:
                    return {"status": "error", "message": f"Invalid status: {status_filter}"}
            
            projects = get_user_projects(self.user_id, status=status_enum)
            
            # Enrich with running status
            runner = self._get_runner()
            for project in projects:
                running_status = runner.get_project_status(project['project_id'])
                project['is_running'] = running_status['data']['is_running']
            
            return {
                "status": "success",
                "data": {
                    "count": len(projects),
                    "projects": projects
                }
            }
            
        except Exception as e:
            self.log_error("list_projects_failed", str(e))
            return {"status": "error", "message": str(e)}
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get overall system status"""
        
        try:
            user_stats = get_user_stats(self.user_id)
            
            runner = self._get_runner()
            running_info = runner.list_running_projects()
            
            user = get_user_by_id(self.user_id)
            
            return {
                "status": "success",
                "data": {
                    "user": {
                        "id": self.user_id,
                        "username": user.get('username') if user else 'Unknown',
                        "is_admin": user.get('is_admin', False) if user else False
                    },
                    "projects": user_stats,
                    "running": running_info.get('data', {})
                }
            }
            
        except Exception as e:
            self.log_error("system_status_failed", str(e))
            return {"status": "error", "message": str(e)}
    
    def get_project_output(self, project_id: str, execution_id: Optional[int] = None) -> Dict[str, Any]:
        """Get project output"""
        
        try:
            project = get_project_by_project_id(project_id)
            if not project:
                return {"status": "error", "message": "Project not found"}
            
            executions = get_project_executions(project['id'], limit=1 if not execution_id else 100)
            
            if execution_id:
                target_exec = next((e for e in executions if e['id'] == execution_id), None)
                if not target_exec:
                    return {"status": "error", "message": "Execution not found"}
                executions = [target_exec]
            
            if not executions:
                return {
                    "status": "success",
                    "message": "No executions found",
                    "data": {"executions": []}
                }
            
            return {
                "status": "success",
                "data": {"executions": executions}
            }
            
        except Exception as e:
            self.log_error("get_output_failed", str(e))
            return {"status": "error", "message": str(e)}
    
    def get_project_logs(self, project_id: str, limit: int = 50) -> Dict[str, Any]:
        """Get project logs"""
        
        try:
            project = get_project_by_project_id(project_id)
            if not project:
                return {"status": "error", "message": "Project not found"}
            
            logs = get_project_logs(project['id'], limit=limit)
            
            return {
                "status": "success",
                "data": {
                    "count": len(logs),
                    "logs": logs
                }
            }
            
        except Exception as e:
            self.log_error("get_logs_failed", str(e))
            return {"status": "error", "message": str(e)}
    
    def restart_project(self, project_id: str) -> Dict[str, Any]:
        """Restart a running project"""
        self.log_action("restart_project", project_id)
        
        try:
            stop_result = self.stop_project(project_id)
            if stop_result['status'] != 'success':
                return stop_result
            
            import time
            time.sleep(1)
            
            start_result = self.execute_project(project_id)
            return start_result
            
        except Exception as e:
            self.log_error("restart_failed", str(e))
            return {"status": "error", "message": str(e)}

__all__ = ['AgentAdmin']
