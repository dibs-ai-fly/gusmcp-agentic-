"""
Xgus MCP Orchestrator - Agent Reviewer
Review dan validasi kode dari Agent Coder
"""

import logging
import json
import ast
import re
from typing import Dict, Any, List, Optional

from agents.base_agent import BaseAgent
from database.models import AgentType, MessageType, ProjectStatus
from core.mcp_protocol import MCPRequest, MCPResponse
from database.db_utils import (
    get_project_by_project_id, update_project_status,
    add_project_review, add_project_log
)
from database.models import LogLevel

logger = logging.getLogger(__name__)

class AgentReviewer(BaseAgent):
    """
    Agent Reviewer - Quality Controller
    
    Responsibilities:
    - Analyze kode untuk syntax errors
    - Check for potential bugs
    - Validate dependencies
    - Detect ModuleNotFoundError potential
    - Approve atau reject kode
    - Send feedback ke Coder atau forward ke Runner
    """
    
    def __init__(self, user_id: int, project_id: Optional[int] = None):
        super().__init__(AgentType.REVIEWER, user_id, project_id)
    
    def process_request(self, request: MCPRequest) -> MCPResponse:
        """Process incoming request"""
        pass
    
    def review_code(self, project_id: str, is_fix: bool = False) -> Dict[str, Any]:
        """
        Review kode project
        """
        self.log_action("review_code", f"Project: {project_id}, is_fix: {is_fix}")
        
        try:
            # Get project
            project = get_project_by_project_id(project_id)
            if not project:
                return {
                    "status": "error",
                    "message": f"Project {project_id} not found"
                }
            
            code = project.get('code_content', '')
            dependencies = project.get('dependencies', [])
            
            # Update status
            update_project_status(project['id'], ProjectStatus.REVIEWING)
            
            # Perform review checks
            issues = []
            suggestions = []
            
            # 1. Syntax Check
            syntax_issues = self._check_syntax(code)
            issues.extend(syntax_issues)
            
            # 2. Import Check
            import_issues = self._check_imports(code, dependencies)
            issues.extend(import_issues)
            
            # 3. Security Check (basic)
            security_issues = self._check_security(code)
            issues.extend(security_issues)
            
            # 4. Best Practices
            best_practice_suggestions = self._check_best_practices(code)
            suggestions.extend(best_practice_suggestions)
            
            # Determine if approved
            critical_issues = [i for i in issues if i.get('severity') == 'critical']
            is_approved = len(critical_issues) == 0
            
            # Create review summary
            review_summary = self._create_review_summary(
                is_approved, issues, suggestions
            )
            
            # Save review to database
            add_project_review(
                project_id=project['id'],
                version=project['version'],
                is_approved=is_approved,
                review_summary=review_summary,
                issues=issues,
                suggestions=suggestions
            )
            
            # Log review
            add_project_log(
                project_id=project['id'],
                message=f"Code review completed - {'Approved' if is_approved else 'Rejected'}",
                level=LogLevel.INFO,
                source="agent_reviewer"
            )
            
            if is_approved:
                # Forward to Runner
                update_project_status(project['id'], ProjectStatus.READY)
                
                self.send_to_agent(
                    to_agent=AgentType.RUNNER,
                    message=json.dumps({
                        "action": "prepare_execution",
                        "project_id": project_id
                    }),
                    message_type=MessageType.REQUEST
                )
                
                self.log_action("code_approved", f"Project {project_id} forwarded to Runner")
                
                return {
                    "status": "success",
                    "message": f"✅ Kode approved! Project {project_id} siap dijalankan.",
                    "data": {
                        "is_approved": True,
                        "review_summary": review_summary,
                        "suggestions": suggestions
                    }
                }
            else:
                # Send back to Coder for fixes
                self.send_to_agent(
                    to_agent=AgentType.CODER,
                    message=json.dumps({
                        "action": "fix_code",
                        "project_id": project_id,
                        "issues": issues
                    }),
                    message_type=MessageType.REQUEST
                )
                
                self.log_action("code_rejected", f"Project {project_id} sent back to Coder")
                
                return {
                    "status": "needs_fix",
                    "message": f"⚠️ Kode memiliki {len(critical_issues)} critical issues. Dikirim kembali ke Coder.",
                    "data": {
                        "is_approved": False,
                        "review_summary": review_summary,
                        "issues": issues
                    }
                }
                
        except Exception as e:
            self.log_error("review_failed", str(e))
            return {
                "status": "error",
                "message": f"❌ Review failed: {str(e)}"
            }
    
    def _check_syntax(self, code: str) -> List[Dict]:
        """Check for syntax errors"""
        issues = []
        
        try:
            ast.parse(code)
        except SyntaxError as e:
            issues.append({
                "type": "syntax_error",
                "severity": "critical",
                "line": e.lineno,
                "message": f"Syntax error: {e.msg}",
                "suggestion": "Fix syntax error before proceeding"
            })
        
        return issues
    
    def _check_imports(self, code: str, dependencies: List[str]) -> List[Dict]:
        """Check if all imports are in dependencies"""
        issues = []
        
        # Extract imports from code
        import_pattern = r'^(?:from\s+(\S+)\s+)?import\s+(\S+)'
        imports = re.findall(import_pattern, code, re.MULTILINE)
        
        # Standard library modules (tidak perlu di dependencies)
        stdlib_modules = {
            'os', 'sys', 'json', 're', 'datetime', 'time', 'math',
            'random', 'collections', 'itertools', 'functools', 'pathlib',
            'typing', 'abc', 'logging', 'argparse', 'subprocess'
        }
        
        # Extract module names from dependencies
        dep_modules = set()
        for dep in dependencies:
            # Handle package==version format
            module_name = dep.split('==')[0].split('>=')[0].split('<=')[0].strip()
            dep_modules.add(module_name.lower())
            
            # Handle common package name mappings
            mappings = {
                'pillow': 'PIL',
                'opencv-python': 'cv2',
                'beautifulsoup4': 'bs4',
                'python-dotenv': 'dotenv'
            }
            if module_name.lower() in mappings:
                dep_modules.add(mappings[module_name.lower()].lower())
        
        # Check each import
        for from_module, import_module in imports:
            module = from_module if from_module else import_module
            base_module = module.split('.')[0].lower()
            
            # Skip if stdlib or already in dependencies
            if base_module in stdlib_modules or base_module in dep_modules:
                continue
            
            issues.append({
                "type": "import_error",
                "severity": "critical",
                "module": base_module,
                "message": f"Module '{base_module}' not in dependencies",
                "suggestion": f"Add '{base_module}' to dependencies or install it"
            })
        
        return issues
    
    def _check_security(self, code: str) -> List[Dict]:
        """Basic security checks"""
        issues = []
        
        # Check for dangerous functions
        dangerous_patterns = [
            (r'eval\s*\(', "Use of eval() is dangerous"),
            (r'exec\s*\(', "Use of exec() is dangerous"),
            (r'__import__\s*\(', "Dynamic imports can be dangerous"),
            (r'os\.system\s*\(', "os.system() can be vulnerable to injection"),
        ]
        
        for pattern, message in dangerous_patterns:
            if re.search(pattern, code):
                issues.append({
                    "type": "security",
                    "severity": "warning",
                    "message": message,
                    "suggestion": "Consider using safer alternatives"
                })
        
        return issues
    
    def _check_best_practices(self, code: str) -> List[Dict]:
        """Check for best practices"""
        suggestions = []
        
        # Check for docstrings
        if '"""' not in code and "'''" not in code:
            suggestions.append({
                "type": "documentation",
                "message": "Consider adding docstrings to functions",
                "priority": "low"
            })
        
        # Check for error handling
        if 'try:' not in code:
            suggestions.append({
                "type": "error_handling",
                "message": "Consider adding try-except blocks for error handling",
                "priority": "medium"
            })
        
        # Check for main guard
        if 'if __name__' not in code:
            suggestions.append({
                "type": "code_structure",
                "message": "Consider adding 'if __name__ == \"__main__\":' guard",
                "priority": "low"
            })
        
        return suggestions
    
    def _create_review_summary(
        self,
        is_approved: bool,
        issues: List[Dict],
        suggestions: List[Dict]
    ) -> str:
        """Create human-readable review summary"""
        
        if is_approved:
            summary = "✅ **Code Review: APPROVED**\n\n"
            summary += "Kode telah lolos semua critical checks.\n"
        else:
            summary = "⚠️ **Code Review: NEEDS FIXING**\n\n"
            critical_count = len([i for i in issues if i['severity'] == 'critical'])
            summary += f"Found {critical_count} critical issue(s) yang harus diperbaiki.\n"
        
        if issues:
            summary += "\n**Issues Found:**\n"
            for i, issue in enumerate(issues, 1):
                summary += f"{i}. [{issue['severity'].upper()}] {issue['message']}\n"
        
        if suggestions:
            summary += "\n**Suggestions:**\n"
            for i, suggestion in enumerate(suggestions, 1):
                summary += f"{i}. {suggestion['message']}\n"
        
        return summary
    
    def review_runtime_error(
        self,
        project_id: str,
        error_message: str,
        stderr: str
    ) -> Dict[str, Any]:
        """
        Review runtime error dan tentukan action
        """
        self.log_action("review_runtime_error", f"Project: {project_id}")
        
        try:
            project = get_project_by_project_id(project_id)
            if not project:
                return {"status": "error", "message": "Project not found"}
            
            # Analyze error
            error_analysis = self._analyze_runtime_error(error_message, stderr)
            
            if error_analysis['is_fixable']:
                # Send to Coder for automatic fix
                self.send_to_agent(
                    to_agent=AgentType.CODER,
                    message=json.dumps({
                        "action": "fix_code",
                        "project_id": project_id,
                        "issues": error_analysis['issues'],
                        "error_message": error_message
                    }),
                    message_type=MessageType.REQUEST
                )
                
                return {
                    "status": "fixing",
                    "message": "🔧 Error terdeteksi. Mengirim ke Coder untuk diperbaiki...",
                    "data": error_analysis
                }
            else:
                # Manual intervention needed
                add_project_log(
                    project_id=project['id'],
                    message=f"Runtime error requires manual fix: {error_message}",
                    level=LogLevel.ERROR,
                    source="agent_reviewer"
                )
                
                return {
                    "status": "manual_fix_needed",
                    "message": "⚠️ Error memerlukan perbaikan manual",
                    "data": error_analysis
                }
                
        except Exception as e:
            self.log_error("runtime_review_failed", str(e))
            return {"status": "error", "message": str(e)}
    
    def _analyze_runtime_error(self, error_message: str, stderr: str) -> Dict[str, Any]:
        """Analyze runtime error untuk determine if fixable"""
        
        is_fixable = False
        issues = []
        
        # Check for ModuleNotFoundError
        if "ModuleNotFoundError" in error_message or "No module named" in error_message:
            match = re.search(r"No module named ['\"](\w+)['\"]", error_message)
            if match:
                module = match.group(1)
                issues.append({
                    "type": "import_error",
                    "severity": "critical",
                    "module": module,
                    "message": f"Missing module: {module}",
                    "suggestion": f"Install module: pip install {module}"
                })
                is_fixable = True
        
        # Check for FileNotFoundError
        elif "FileNotFoundError" in error_message:
            issues.append({
                "type": "file_error",
                "severity": "critical",
                "message": "File or directory not found",
                "suggestion": "Check file paths and ensure files exist"
            })
            is_fixable = False  # Needs manual check
        
        # Check for common errors
        elif "AttributeError" in error_message:
            issues.append({
                "type": "attribute_error",
                "severity": "critical",
                "message": "Attribute error in code",
                "suggestion": "Check object attributes and method calls"
            })
            is_fixable = False
        
        return {
            "is_fixable": is_fixable,
            "issues": issues,
            "error_message": error_message,
            "stderr": stderr
        }

__all__ = ['AgentReviewer']
