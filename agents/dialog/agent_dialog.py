"""
Xgus MCP Orchestrator - Agent Dialog
Gateway untuk interaksi user dengan sistem
"""

import logging
from typing import Dict, Any, Optional, List
import json
import uuid

from agents.base_agent import BaseAgent
from database.models import AgentType, MessageType
from core.mcp_protocol import MCPRequest, MCPResponse, MCPCommand, MCPStatus
from database.db_utils import (
    get_user_projects, get_project_by_project_id,
    create_project, get_user_stats
)

logger = logging.getLogger(__name__)

class AgentDialog(BaseAgent):
    """
    Agent Dialog - User Gateway
    
    Responsibilities:
    - Menerima input dari user via Streamlit UI
    - Menerjemahkan natural language ke task
    - Validasi dependency requirements
    - Routing request ke agent yang tepat
    - Maintain conversation memory
    """
    
    def __init__(self, user_id: int, project_id: Optional[int] = None):
        super().__init__(AgentType.DIALOG, user_id, project_id)
        self.conversation_history = []
    
    def process_request(self, request: MCPRequest) -> MCPResponse:
        """Process incoming request"""
        command = request.command
        params = request.parameters
        
        if command == MCPCommand.CREATE_PROJECT:
            return self._handle_create_project(request)
        elif command == MCPCommand.GET_STATUS:
            return self._handle_get_status(request)
        else:
            return MCPResponse.error(
                request.request_id,
                f"Unknown command: {command.value}"
            )
    
    def chat(self, user_message: str) -> Dict[str, Any]:
        """
        Main chat interface dengan user
        Parse user intent dan route ke handler yang tepat
        """
        self.log_action("chat", f"User: {user_message[:100]}")
        
        # Simpan ke conversation history
        self.conversation_history.append({
            "role": "user",
            "message": user_message,
            "timestamp": self._get_timestamp()
        })
        
        # Parse intent dari user message
        intent = self._parse_user_intent(user_message)
        
        # Route berdasarkan intent
        if intent["type"] == "list_projects":
            response = self._handle_list_projects()
        elif intent["type"] == "run_project":
            response = self._handle_run_request(intent)
        elif intent["type"] == "get_status":
            response = self._handle_status_request(intent)
        elif intent["type"] == "help":
            response = self._handle_help_request()
        elif intent["type"] == "upgrade_project":
            response = self._handle_upgrade_request(intent)
        else:
            response = self._handle_general_chat(user_message)
        
        # Simpan response ke history
        self.conversation_history.append({
            "role": "assistant",
            "message": response["message"],
            "timestamp": self._get_timestamp()
        })
        
        return response
    
    def _parse_user_intent(self, message: str) -> Dict[str, Any]:
        """Parse user intent dari natural language"""
        message_lower = message.lower()
        
        # Help intent
        if any(kw in message_lower for kw in ["help", "bantuan", "apa yang bisa", "what can"]):
            return {"type": "help"}
        
        # Upgrade project intent
        if any(kw in message_lower for kw in ["upgrade", "update", "perbaiki", "fix", "tambah fitur", "add feature"]):
            return {
                "type": "upgrade_project",
                "description": message
            }
        
        # List projects intent
        if any(kw in message_lower for kw in ["list", "tampilkan", "lihat", "show"]) and \
           any(kw in message_lower for kw in ["project", "proyek"]):
            return {"type": "list_projects"}
        
        # Run project intent
        if any(kw in message_lower for kw in ["run", "jalankan", "execute", "start"]):
            return {
                "type": "run_project",
                "description": message
            }
        
        # Status intent
        if any(kw in message_lower for kw in ["status", "how", "bagaimana"]):
            return {"type": "get_status"}
        
        return {"type": "general_chat"}
    
    def _handle_project_creation(self, intent: Dict) -> Dict[str, Any]:
        """Handle project creation request - RESTORED METHOD"""
        project_type = intent.get("project_type", "general")
        description = intent.get("description", "")
        
        # Generate project ID
        project_id = f"{project_type}_{uuid.uuid4().hex[:8]}"
        
        # Determine dependencies
        dependencies = self._suggest_dependencies(project_type)
        
        # Create project
        try:
            project_dict = create_project(
                user_id=self.user_id,
                project_id=project_id,
                name=f"{project_type.replace('_', ' ').title()}",
                description=description,
                dependencies=dependencies
            )
            
            self.log_action("project_created", project_id)
            
            return {
                "status": "success",
                "message": f"✅ Project {project_id} created successfully!",
                "data": {
                    "project_id": project_id,
                    "dependencies": dependencies,
                    "next_step": "Code generation in progress..."
                }
            }
        except Exception as e:
            self.log_error("project_creation_failed", str(e))
            return {
                "status": "error",
                "message": f"❌ Failed to create project: {str(e)}"
            }
    
    def _suggest_dependencies(self, project_type: str) -> List[str]:
        """Suggest dependencies based on project type"""
        dependency_map = {
            "video_generator": [
                "moviepy==1.0.3",
                "opencv-python==4.8.1.78",
                "Pillow==10.4.0",
                "numpy==1.26.4"
            ],
            "web_scraper": [
                "beautifulsoup4==4.12.2",
                "selenium==4.14.0",
                "requests==2.31.0",
                "pandas==2.1.1"
            ],
            "youtube_tool": [
                "pytube==15.0.0",
                "yt-dlp",
                "moviepy==1.0.3"
            ],
            "general": [
                "requests==2.31.0",
                "pandas==2.1.1"
            ]
        }
        
        return dependency_map.get(project_type, dependency_map["general"])
    
    def _handle_list_projects(self) -> Dict[str, Any]:
        """Handle list projects request"""
        try:
            projects = get_user_projects(self.user_id)
            
            if not projects:
                return {
                    "status": "success",
                    "message": "📂 No projects yet. Create one using the form above!",
                    "data": {"projects": []}
                }
            
            project_list = "\n".join([
                f"• **{p['name']}** (`{p['project_id']}`) - Status: `{p['status']}`"
                for p in projects
            ])
            
            return {
                "status": "success",
                "message": f"📂 **Your Projects ({len(projects)}):**\n\n{project_list}",
                "data": {"projects": projects}
            }
        except Exception as e:
            self.log_error("list_projects_failed", str(e))
            return {
                "status": "error",
                "message": f"❌ Failed to load projects: {str(e)}"
            }
    
    def _handle_run_request(self, intent: Dict) -> Dict[str, Any]:
        """Handle run project request"""
        description = intent.get("description", "")
        
        words = description.split()
        project_id = None
        for word in words:
            if "_" in word:
                project_id = word
                break
        
        if not project_id:
            return {
                "status": "error",
                "message": "❌ Project ID not found. Format: 'run <project_id>'"
            }
        
        self.send_to_agent(
            to_agent=AgentType.ADMIN,
            message=json.dumps({
                "action": "run_project",
                "project_id": project_id
            }),
            message_type=MessageType.REQUEST
        )
        
        return {
            "status": "pending",
            "message": f"🚀 Request sent to run '{project_id}'!",
            "data": {"project_id": project_id}
        }
    
    def _handle_upgrade_request(self, intent: Dict) -> Dict[str, Any]:
        """Handle project upgrade request"""
        description = intent.get("description", "")
        
        # Extract project_id
        words = description.split()
        project_id = None
        for word in words:
            if "_" in word:
                project_id = word
                break
        
        if not project_id:
            return {
                "status": "info",
                "message": "💡 **To upgrade a project:**\n\nFormat: 'upgrade <project_id> with <feature description>'\n\nExample: 'upgrade video_gen_abc123 with audio support'"
            }
        
        # Send to Agent Admin for processing
        self.send_to_agent(
            to_agent=AgentType.ADMIN,
            message=json.dumps({
                "action": "upgrade_project",
                "project_id": project_id,
                "upgrade_description": description
            }),
            message_type=MessageType.REQUEST
        )
        
        return {
            "status": "success",
            "message": f"🔧 Upgrade request sent for '{project_id}'!\n\nThe system will analyze and apply changes automatically.",
            "data": {"project_id": project_id}
        }
    
    def _handle_status_request(self, intent: Dict) -> Dict[str, Any]:
        """Handle status request"""
        try:
            stats = get_user_stats(self.user_id)
            
            message = f"""📊 **System Status:**

• Total Projects: **{stats['total_projects']}**
• Ready Projects: **{stats['ready_projects']}**
• Running Projects: **{stats['running_projects']}**
"""
            
            return {
                "status": "success",
                "message": message,
                "data": stats
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"❌ Failed to get status: {str(e)}"
            }
    
    def _handle_help_request(self) -> Dict[str, Any]:
        """Handle help request"""
        help_text = """👋 **Hello! I'm Agent Dialog - Your Assistant!**

I can help you with:

📋 **Information:**
• "list projects" - View all your projects
• "status" - Check system status
• "help" - Show this message

▶️ **Running Projects:**
• "run <project_id>" - Execute project
• Or use **Run Project** page

🔧 **Upgrading Projects:**
• "upgrade <project_id> with <feature>" - Add features
• "fix <project_id>" - Fix errors
• Example: "upgrade video_gen_abc with audio support"

➕ **Creating New Projects:**
• Use the **form above** to create projects
• Select project type and description
• Click "Create Project"

💬 **Chat:**
• Ask me anything about the system
• I'll provide relevant information

**How can I help you today?** 😊
"""
        
        return {
            "status": "success",
            "message": help_text
        }
    
    def _handle_general_chat(self, message: str) -> Dict[str, Any]:
        """Handle general chat"""
        
        if any(kw in message.lower() for kw in ["buat", "create", "bikin"]):
            return {
                "status": "info",
                "message": """💡 **To create a new project:**

1. Use the **form above** on this page
2. Select **Project Type**
3. Fill **Description**
4. Click **"Create Project"**

The system will automatically:
✓ Generate code
✓ Review code
✓ Prepare for execution

**Chat is for Q&A, not project creation!** 😊
"""
            }
        
        return {
            "status": "success",
            "message": """🤔 I'm not sure how to answer that.

💡 **What I can help with:**
• Project information ("list projects")
• System status ("status")
• How to use the system ("help")
• Upgrade projects ("upgrade <project_id>")

**Or use the navigation menu:**
• **Dashboard** - Overview
• **Projects** - Manage projects
• **Run Project** - Execute projects
• **Logs** - View logs & history

Need help? 😊
"""
        }
    
    def _handle_create_project(self, request: MCPRequest) -> MCPResponse:
        """Handle create project via MCP"""
        params = request.parameters
        
        try:
            project_dict = create_project(
                user_id=self.user_id,
                project_id=params.get("project_id"),
                name=params.get("name"),
                description=params.get("description", ""),
                dependencies=params.get("dependencies", [])
            )
            
            return MCPResponse.success(request.request_id, data=project_dict)
        except Exception as e:
            return MCPResponse.error(request.request_id, str(e))
    
    def _handle_get_status(self, request: MCPRequest) -> MCPResponse:
        """Handle get status via MCP"""
        try:
            stats = get_user_stats(self.user_id)
            return MCPResponse.success(request.request_id, data=stats)
        except Exception as e:
            return MCPResponse.error(request.request_id, str(e))
    
    def _get_timestamp(self) -> str:
        """Get current timestamp"""
        from datetime import datetime
        return datetime.utcnow().isoformat()

__all__ = ['AgentDialog']
