"""
Xgus MCP Orchestrator - Agent Runner
Execute dan monitor project
"""

import logging
import json
import subprocess
import threading
import time
from typing import Dict, Any, Optional
from pathlib import Path
import signal
import psutil

from agents.base_agent import BaseAgent
from database.models import AgentType, MessageType, ProjectStatus
from core.mcp_protocol import MCPRequest, MCPResponse
from database.db_utils import (
    get_project_by_project_id, update_project_status,
    create_execution, update_execution_result,
    add_project_log
)
from database.models import LogLevel
from config.settings import PROJECT_STORAGE_PATH

logger = logging.getLogger(__name__)

class AgentRunner(BaseAgent):
    """
    Agent Runner - Project Executor
    
    Responsibilities:
    - Execute projects dalam virtual environment
    - Monitor running processes
    - Capture stdout/stderr
    - Handle runtime errors
    - Send errors back to Reviewer
    - Provide process control (start/stop/restart)
    """
    
    def __init__(self, user_id: int, project_id: Optional[int] = None):
        super().__init__(AgentType.RUNNER, user_id, project_id)
        self.running_processes = {}  # {project_id: process_info}
    
    def process_request(self, request: MCPRequest) -> MCPResponse:
        """Process incoming request"""
        pass
    
    def prepare_execution(self, project_id: str) -> Dict[str, Any]:
        """Prepare project for execution"""
        self.log_action("prepare_execution", f"Project: {project_id}")
        
        try:
            project = get_project_by_project_id(project_id)
            if not project:
                return {"status": "error", "message": "Project not found"}
            
            # Verify project status
            if project['status'] != ProjectStatus.READY.value:
                return {
                    "status": "error",
                    "message": f"Project not ready. Current status: {project['status']}"
                }
            
            # Verify code exists
            project_dir = PROJECT_STORAGE_PATH / project_id
            main_file = project_dir / "main.py"
            
            if not main_file.exists():
                return {
                    "status": "error",
                    "message": "Project code file not found"
                }
            
            self.log_action("execution_prepared", project_id)
            
            return {
                "status": "success",
                "message": f"✅ Project {project_id} siap dijalankan",
                "data": {
                    "project_id": project_id,
                    "code_path": str(main_file)
                }
            }
            
        except Exception as e:
            self.log_error("preparation_failed", str(e))
            return {"status": "error", "message": str(e)}
    
    def run_project(self, project_id: str) -> Dict[str, Any]:
        """
        Execute project
        """
        self.log_action("run_project", f"Project: {project_id}")
        
        try:
            project = get_project_by_project_id(project_id)
            if not project:
                return {"status": "error", "message": "Project not found"}
            
            # Check if already running
            if project_id in self.running_processes:
                return {
                    "status": "error",
                    "message": f"Project {project_id} is already running"
                }
            
            # Update status
            update_project_status(project['id'], ProjectStatus.RUNNING)
            
            # Create execution record
            execution = create_execution(project_id=project['id'])
            execution_id = execution['id']
            
            # Get code path
            project_dir = PROJECT_STORAGE_PATH / project_id
            main_file = project_dir / "main.py"
            
            # Start execution in background thread
            thread = threading.Thread(
                target=self._execute_project,
                args=(project, execution_id, main_file),
                daemon=True
            )
            thread.start()
            
            # Store process info
            self.running_processes[project_id] = {
                "thread": thread,
                "execution_id": execution_id,
                "started_at": time.time()
            }
            
            add_project_log(
                project_id=project['id'],
                message=f"Project execution started (execution_id: {execution_id})",
                level=LogLevel.INFO,
                source="agent_runner",
                execution_id=execution_id
            )
            
            return {
                "status": "success",
                "message": f"🚀 Project {project_id} started!",
                "data": {
                    "execution_id": execution_id,
                    "project_id": project_id
                }
            }
            
        except Exception as e:
            self.log_error("run_failed", str(e))
            return {"status": "error", "message": str(e)}
    
    def _execute_project(self, project: Dict, execution_id: int, code_path: Path):
        """
        Execute project code (runs in background thread)
        """
        project_id = project['project_id']
        
        try:
            self.log_action("executing", f"Project: {project_id}")
            
            # Execute using Python subprocess
            # Use venv python if available
            venv_python = Path("venv/bin/python")
            python_cmd = str(venv_python) if venv_python.exists() else "python3"
            
            process = subprocess.Popen(
                [python_cmd, str(code_path)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                cwd=code_path.parent
            )
            
            # Store PID
            pid = process.pid
            self.running_processes[project_id]['pid'] = pid
            
            # Wait for completion
            stdout, stderr = process.communicate(timeout=300)  # 5 min timeout
            exit_code = process.returncode
            
            # Determine success
            success = exit_code == 0
            
            # Update execution result
            update_execution_result(
                execution_id=execution_id,
                success=success,
                exit_code=exit_code,
                stdout=stdout,
                stderr=stderr,
                error_message=stderr if not success else None
            )
            
            # Log output
            add_project_log(
                project_id=project['id'],
                message=f"Execution completed with exit code {exit_code}",
                level=LogLevel.INFO if success else LogLevel.ERROR,
                source="agent_runner",
                execution_id=execution_id
            )
            
            if success:
                # Update project status
                update_project_status(project['id'], ProjectStatus.READY)
                
                # Record successful run
                from database.connection import get_db
                from database.models import Project
                with get_db() as db:
                    proj = db.query(Project).filter(Project.id == project['id']).first()
                    if proj:
                        proj.record_run(success=True)
                
                self.log_action("execution_success", project_id)
                
            else:
                # Runtime error occurred
                update_project_status(project['id'], ProjectStatus.ERROR)
                
                # Record failed run
                from database.connection import get_db
                from database.models import Project
                with get_db() as db:
                    proj = db.query(Project).filter(Project.id == project['id']).first()
                    if proj:
                        proj.record_run(success=False)
                
                # Send to Reviewer for error analysis
                self.send_to_agent(
                    to_agent=AgentType.REVIEWER,
                    message=json.dumps({
                        "action": "review_runtime_error",
                        "project_id": project_id,
                        "error_message": stderr,
                        "execution_id": execution_id
                    }),
                    message_type=MessageType.ERROR
                )
                
                self.log_error("execution_failed", f"{project_id}: {stderr[:200]}")
            
        except subprocess.TimeoutExpired:
            # Timeout
            process.kill()
            update_execution_result(
                execution_id=execution_id,
                success=False,
                exit_code=-1,
                error_message="Execution timeout (5 minutes)"
            )
            update_project_status(project['id'], ProjectStatus.ERROR)
            self.log_error("execution_timeout", project_id)
            
        except Exception as e:
            # Unexpected error
            update_execution_result(
                execution_id=execution_id,
                success=False,
                exit_code=-1,
                error_message=str(e)
            )
            update_project_status(project['id'], ProjectStatus.ERROR)
            self.log_error("execution_exception", f"{project_id}: {str(e)}")
            
        finally:
            # Clean up
            if project_id in self.running_processes:
                del self.running_processes[project_id]
    
    def stop_project(self, project_id: str) -> Dict[str, Any]:
        """Stop running project"""
        self.log_action("stop_project", project_id)
        
        try:
            if project_id not in self.running_processes:
                return {
                    "status": "error",
                    "message": f"Project {project_id} is not running"
                }
            
            process_info = self.running_processes[project_id]
            pid = process_info.get('pid')
            
            if pid:
                try:
                    # Kill process gracefully
                    proc = psutil.Process(pid)
                    proc.terminate()
                    proc.wait(timeout=5)
                except psutil.NoSuchProcess:
                    pass
                except psutil.TimeoutExpired:
                    proc.kill()
            
            # Update status
            project = get_project_by_project_id(project_id)
            if project:
                update_project_status(project['id'], ProjectStatus.STOPPED)
            
            # Remove from running processes
            del self.running_processes[project_id]
            
            self.log_action("project_stopped", project_id)
            
            return {
                "status": "success",
                "message": f"🛑 Project {project_id} stopped"
            }
            
        except Exception as e:
            self.log_error("stop_failed", str(e))
            return {"status": "error", "message": str(e)}
    
    def get_project_status(self, project_id: str) -> Dict[str, Any]:
        """Get running status of project"""
        
        is_running = project_id in self.running_processes
        
        if is_running:
            process_info = self.running_processes[project_id]
            uptime = time.time() - process_info['started_at']
            
            return {
                "status": "running",
                "data": {
                    "is_running": True,
                    "uptime_seconds": uptime,
                    "execution_id": process_info['execution_id']
                }
            }
        else:
            return {
                "status": "stopped",
                "data": {
                    "is_running": False
                }
            }
    
    def list_running_projects(self) -> Dict[str, Any]:
        """List all running projects"""
        
        running = []
        for project_id, info in self.running_processes.items():
            running.append({
                "project_id": project_id,
                "execution_id": info['execution_id'],
                "uptime_seconds": time.time() - info['started_at']
            })
        
        return {
            "status": "success",
            "data": {
                "count": len(running),
                "projects": running
            }
        }

__all__ = ['AgentRunner']
