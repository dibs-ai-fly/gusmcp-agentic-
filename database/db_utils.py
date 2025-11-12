"""
Xgus MCP Orchestrator - Database Utilities
Helper functions untuk operasi database umum
"""

import logging
from typing import Optional, List, Dict, Any
from sqlalchemy import func

from database.connection import get_db
from database.models import (
    User, Project, ProjectStatus, AgentContext,
    ProjectLog, LogLevel, ProjectReview, ProjectExecution
)

logger = logging.getLogger(__name__)

# ============ USER OPERATIONS ============

def get_user_by_username(username: str) -> Optional[Dict]:
    """Get user by username - returns dict"""
    with get_db() as db:
        user = db.query(User).filter(User.username == username).first()
        return user.to_dict() if user else None

def get_user_by_id(user_id: int) -> Optional[Dict]:
    """Get user by ID - returns dict"""
    with get_db() as db:
        user = db.query(User).filter(User.id == user_id).first()
        return user.to_dict() if user else None

def get_user_by_token(api_token: str) -> Optional[Dict]:
    """Get user by API token - returns dict"""
    with get_db() as db:
        user = db.query(User).filter(User.api_token == api_token).first()
        return user.to_dict() if user else None

def create_user(username: str, email: str, password: str, **kwargs) -> Dict:
    """Create new user - returns dict"""
    with get_db() as db:
        user = User(username=username, email=email, **kwargs)
        user.set_password(password)
        user.generate_api_token()
        
        db.add(user)
        db.flush()
        db.refresh(user)
        
        user_dict = user.to_dict()
        user_dict['api_token'] = user.api_token  # Include token untuk response
        
        logger.info(f"✅ User created: {username}")
        return user_dict

def authenticate_user(username: str, password: str) -> Optional[Dict]:
    """Authenticate user - returns dict if success"""
    with get_db() as db:
        user = db.query(User).filter(User.username == username).first()
        if user and user.check_password(password):
            user.update_last_login()
            db.flush()
            user_dict = user.to_dict()
            user_dict['api_token'] = user.api_token
            return user_dict
        return None

# ============ PROJECT OPERATIONS ============

def get_project_by_id(project_id: int) -> Optional[Dict]:
    """Get project by ID - returns dict"""
    with get_db() as db:
        project = db.query(Project).filter(Project.id == project_id).first()
        return project.to_dict() if project else None

def get_project_by_project_id(project_id: str) -> Optional[Dict]:
    """Get project by project_id string - returns dict"""
    with get_db() as db:
        project = db.query(Project).filter(Project.project_id == project_id).first()
        return project.to_dict() if project else None

def get_user_projects(user_id: int, status: Optional[ProjectStatus] = None) -> List[Dict]:
    """Get all projects for a user - returns list of dicts"""
    with get_db() as db:
        query = db.query(Project).filter(Project.user_id == user_id)
        
        if status:
            query = query.filter(Project.status == status)
        
        projects = query.order_by(Project.created_at.desc()).all()
        return [p.to_dict() for p in projects]

def create_project(
    user_id: int,
    project_id: str,
    name: str,
    description: str = None,
    **kwargs
) -> Dict:
    """Create new project - returns dict"""
    with get_db() as db:
        project = Project(
            user_id=user_id,
            project_id=project_id,
            name=name,
            description=description,
            **kwargs
        )
        
        db.add(project)
        db.flush()
        db.refresh(project)
        
        project_dict = project.to_dict()
        
        logger.info(f"✅ Project created: {project_id}")
        return project_dict

def update_project_code(project_id: int, code: str, dependencies: List[str] = None) -> Optional[Dict]:
    """Update project code and dependencies - returns dict"""
    with get_db() as db:
        project = db.query(Project).filter(Project.id == project_id).first()
        if project:
            project.code_content = code
            if dependencies:
                project.dependencies = dependencies
            project.increment_version()
            db.flush()
            db.refresh(project)
            
            logger.info(f"✅ Project {project.project_id} updated to v{project.version}")
            return project.to_dict()
        return None

def update_project_status(project_id: int, status: ProjectStatus) -> Optional[Dict]:
    """Update project status - returns dict"""
    with get_db() as db:
        project = db.query(Project).filter(Project.id == project_id).first()
        if project:
            project.update_status(status)
            db.flush()
            db.refresh(project)
            
            logger.info(f"✅ Project {project.project_id} status: {status.value}")
            return project.to_dict()
        return None

# ============ PROJECT LOG OPERATIONS ============

def add_project_log(
    project_id: int,
    message: str,
    level: LogLevel = LogLevel.INFO,
    source: str = None,
    execution_id: int = None
) -> Dict:
    """Add log entry for project - returns dict"""
    with get_db() as db:
        log = ProjectLog(
            project_id=project_id,
            level=level,
            message=message,
            source=source,
            execution_id=execution_id
        )
        db.add(log)
        db.flush()
        db.refresh(log)
        
        return log.to_dict()

def get_project_logs(
    project_id: int,
    level: Optional[LogLevel] = None,
    limit: int = 100
) -> List[Dict]:
    """Get project logs - returns list of dicts"""
    with get_db() as db:
        query = db.query(ProjectLog).filter(ProjectLog.project_id == project_id)
        
        if level:
            query = query.filter(ProjectLog.level == level)
        
        logs = query.order_by(ProjectLog.created_at.desc()).limit(limit).all()
        return [log.to_dict() for log in logs]

# ============ PROJECT REVIEW OPERATIONS ============

def add_project_review(
    project_id: int,
    version: int,
    is_approved: bool,
    review_summary: str,
    issues: List[Dict] = None,
    suggestions: List[Dict] = None
) -> Dict:
    """Add review for project - returns dict"""
    with get_db() as db:
        review = ProjectReview(
            project_id=project_id,
            version=version,
            is_approved=is_approved,
            review_summary=review_summary,
            issues=issues or [],
            suggestions=suggestions or []
        )
        db.add(review)
        db.flush()
        db.refresh(review)
        
        logger.info(f"✅ Review added for project {project_id} v{version}")
        return review.to_dict()

def get_latest_review(project_id: int) -> Optional[Dict]:
    """Get latest review for project - returns dict"""
    with get_db() as db:
        review = db.query(ProjectReview).filter(
            ProjectReview.project_id == project_id
        ).order_by(ProjectReview.created_at.desc()).first()
        
        return review.to_dict() if review else None

# ============ PROJECT EXECUTION OPERATIONS ============

def create_execution(project_id: int, pid: int = None) -> Dict:
    """Create new execution record - returns dict"""
    from datetime import datetime
    
    with get_db() as db:
        execution = ProjectExecution(
            project_id=project_id,
            pid=pid,
            started_at=datetime.utcnow()
        )
        db.add(execution)
        db.flush()
        db.refresh(execution)
        
        logger.info(f"✅ Execution started for project {project_id}")
        return execution.to_dict()

def update_execution_result(
    execution_id: int,
    success: bool,
    exit_code: int = 0,
    stdout: str = None,
    stderr: str = None,
    error_message: str = None
) -> Optional[Dict]:
    """Update execution result - returns dict"""
    with get_db() as db:
        execution = db.query(ProjectExecution).filter(
            ProjectExecution.id == execution_id
        ).first()
        
        if execution:
            execution.mark_completed(success, exit_code, error_message)
            execution.stdout = stdout
            execution.stderr = stderr
            db.flush()
            db.refresh(execution)
            
            logger.info(f"✅ Execution {execution_id} completed: {'success' if success else 'failed'}")
            return execution.to_dict()
        return None

def get_project_executions(project_id: int, limit: int = 10) -> List[Dict]:
    """Get execution history for project - returns list of dicts"""
    with get_db() as db:
        executions = db.query(ProjectExecution).filter(
            ProjectExecution.project_id == project_id
        ).order_by(ProjectExecution.started_at.desc()).limit(limit).all()
        
        return [exec.to_dict() for exec in executions]

# ============ STATISTICS ============

def get_user_stats(user_id: int) -> Dict[str, Any]:
    """Get statistics for user"""
    with get_db() as db:
        total_projects = db.query(func.count(Project.id)).filter(
            Project.user_id == user_id
        ).scalar()
        
        ready_projects = db.query(func.count(Project.id)).filter(
            Project.user_id == user_id,
            Project.status == ProjectStatus.READY
        ).scalar()
        
        running_projects = db.query(func.count(Project.id)).filter(
            Project.user_id == user_id,
            Project.status == ProjectStatus.RUNNING
        ).scalar()
        
        return {
            "total_projects": total_projects,
            "ready_projects": ready_projects,
            "running_projects": running_projects
        }

def get_project_stats(project_id: int) -> Dict[str, Any]:
    """Get statistics for project"""
    with get_db() as db:
        project = db.query(Project).filter(Project.id == project_id).first()
        
        if not project:
            return {}
        
        total_logs = db.query(func.count(ProjectLog.id)).filter(
            ProjectLog.project_id == project_id
        ).scalar()
        
        error_logs = db.query(func.count(ProjectLog.id)).filter(
            ProjectLog.project_id == project_id,
            ProjectLog.level == LogLevel.ERROR
        ).scalar()
        
        return {
            "run_count": project.run_count,
            "success_count": project.success_count,
            "error_count": project.error_count,
            "total_logs": total_logs,
            "error_logs": error_logs,
            "version": project.version
        }

__all__ = [
    'get_user_by_username',
    'get_user_by_id',
    'get_user_by_token',
    'create_user',
    'authenticate_user',
    'get_project_by_id',
    'get_project_by_project_id',
    'get_user_projects',
    'create_project',
    'update_project_code',
    'update_project_status',
    'add_project_log',
    'get_project_logs',
    'add_project_review',
    'get_latest_review',
    'create_execution',
    'update_execution_result',
    'get_project_executions',
    'get_user_stats',
    'get_project_stats'
]
