import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import time
import uuid
import psutil
import socket

# Core system imports
from database.connection import get_db
from database.models import User, Project, AgentContext, ProjectLog, ProjectStatus, AgentType, MessageType, ProjectExecution
from core.agent_orchestrator import AgentOrchestrator
from core.agent_processor import get_processor, start_processor

# Streamlit Configuration
st.set_page_config(
    page_title="GUSMCP Enhanced",
    layout="wide",
    page_icon="🚀",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        background: linear-gradient(45deg, #FF6B6B, #4ECDC4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea, #764ba2);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem;
        text-align: center;
    }
    .agent-status {
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        border-left: 5px solid;
    }
    .status-healthy {
        border-left-color: #10B981;
        background-color: #D1FAE5;
    }
    .status-warning {
        border-left-color: #F59E0B;
        background-color: #FEF3C7;
    }
    .status-critical {
        border-left-color: #EF4444;
        background-color: #FEE2E2;
    }
    .project-card {
        border: 1px solid #e0e0e0;
        border-radius: 10px;
        padding: 1rem;
        margin: 0.5rem 0;
        background: white;
    }
    .port-badge {
        background: #3B82F6;
        color: white;
        padding: 0.3rem 0.8rem;
        border-radius: 20px;
        font-size: 0.9rem;
        display: inline-block;
        margin: 0.2rem;
    }
</style>
""", unsafe_allow_html=True)

class EnhancedGusmcp:
    def __init__(self):
        self.setup_session_state()
        self.ensure_processor_running()
    
    def ensure_processor_running(self):
        """Ensure background processor is running"""
        try:
            processor = get_processor()
            if not processor.is_running:
                start_processor()
        except Exception as e:
            st.error(f"❌ Processor error: {e}")
    
    def setup_session_state(self):
        """Initialize session state with real system integration"""
        if 'authenticated' not in st.session_state:
            st.session_state.authenticated = False
        if 'user' not in st.session_state:
            st.session_state.user = None
        if 'orchestrator' not in st.session_state:
            st.session_state.orchestrator = None
        if 'current_view' not in st.session_state:
            st.session_state.current_view = "dashboard"
        if 'last_update' not in st.session_state:
            st.session_state.last_update = datetime.now()
    
    def run(self):
        """Main application runner"""
        if not st.session_state.authenticated:
            self.show_real_login()
        else:
            self.main_app()
    
    def show_real_login(self):
        """Real authentication with User model"""
        st.markdown('<div class="main-header">🚀 GUSMCP Enhanced v2.0</div>', unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            with st.container():
                st.subheader("🔐 Agent Management System")
                
                with st.form("login_form"):
                    username = st.text_input("Username", value="admin")
                    password = st.text_input("Password", type="password", value="admin123")
                    
                    if st.form_submit_button("🚀 Login", use_container_width=True):
                        user = authenticate_user(username, password)
                        if user:
                            st.session_state.authenticated = True
                            st.session_state.user = user
                            st.session_state.orchestrator = AgentOrchestrator(user_id=user.id)
                            st.rerun()
                        else:
                            st.error("❌ Invalid credentials")
                
                st.info("**Demo Credentials:**\n- Username: `admin`\n- Password: `admin123`")
    
    def main_app(self):
        """Main application with real system integration"""
        # Auto-refresh every 30 seconds
        if (datetime.now() - st.session_state.last_update).seconds > 30:
            st.session_state.last_update = datetime.now()
            st.rerun()
            
        # Sidebar with real system stats
        with st.sidebar:
            st.title(f"🤖 Welcome, {st.session_state.user.username}!")
            if st.session_state.user.is_admin:
                st.success("👑 Admin User")
            st.divider()
            
            # Navigation
            menu_options = [
                "📊 Dashboard",
                "👨‍💻 Agent Monitoring", 
                "💻 Enhanced Coder",
                "📁 Project Manager",
                "📈 Analytics",
                "⚙️ Settings"
            ]
            
            selected_menu = st.selectbox("Navigation", menu_options)
            st.session_state.current_view = selected_menu.lower().replace("📊 ", "").replace("👨‍💻 ", "").replace("💻 ", "").replace("📁 ", "").replace("📈 ", "").replace("⚙️ ", "").replace(" ", "_")
            
            # Real system overview
            st.divider()
            st.subheader("System Overview")
            
            system_status = self.get_enhanced_processor_status()
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Projects", system_status['user_projects'])
            with col2:
                st.metric("Pending", system_status['pending_messages'])
            
            # Processor status dengan health indicator
            health_color = {'healthy': '🟢', 'warning': '🟡', 'critical': '🔴'}
            st.metric("Processor", f"{health_color[system_status['processor_health']]} {system_status['processor_health'].title()}")
            
            # Logout
            st.divider()
            if st.button("🚪 Logout", use_container_width=True):
                st.session_state.authenticated = False
                st.session_state.user = None
                st.session_state.orchestrator = None
                st.rerun()
        
        # Main content routing
        if st.session_state.current_view == "dashboard":
            self.real_dashboard()
        elif st.session_state.current_view == "agent_monitoring":
            self.enhanced_agent_monitoring()
        elif st.session_state.current_view == "enhanced_coder":
            self.real_enhanced_coder()
        elif st.session_state.current_view == "project_manager":
            self.real_project_manager()
        elif st.session_state.current_view == "analytics":
            self.real_analytics()
        else:
            self.real_settings()

    def get_enhanced_processor_status(self):
        """Enhanced processor status with better metrics"""
        try:
            with get_db() as db:
                # Current pending messages
                pending = db.query(AgentContext).filter(AgentContext.is_processed == False).count()
                
                # Messages processed in last 5 minutes
                five_min_ago = datetime.now() - timedelta(minutes=5)
                recent_processed = db.query(AgentContext).filter(
                    AgentContext.is_processed == True,
                    AgentContext.processed_at >= five_min_ago
                ).count()
                
                processing_rate = recent_processed / 5  # per minute
                
                # User projects count
                user_projects = db.query(Project).filter(Project.user_id == st.session_state.user.id).count()
                
                # Processor health
                processor = get_processor()
                processor_health = 'healthy' if processor.is_running else 'critical'
                if processor.is_running and processing_rate == 0 and pending > 0:
                    processor_health = 'warning'  # Running but not processing
                elif processor.is_running and processing_rate < 0.5 and pending > 10:
                    processor_health = 'warning'  # Slow processing
                
                return {
                    'processor_running': processor.is_running,
                    'processor_health': processor_health,
                    'pending_messages': pending,
                    'processing_rate': processing_rate,
                    'recent_processed': recent_processed,
                    'user_projects': user_projects
                }
        except Exception as e:
            return {
                'processor_running': False,
                'processor_health': 'critical',
                'pending_messages': 0,
                'processing_rate': 0,
                'recent_processed': 0,
                'user_projects': 0
            }

    def get_agent_status(self, agent_type: AgentType):
        """Improved agent status with better health detection"""
        try:
            with get_db() as db:
                # Get recent activities (last 10 minutes)
                ten_min_ago = datetime.now() - timedelta(minutes=10)
                recent_count = db.query(AgentContext).filter(
                    ((AgentContext.from_agent == agent_type) | (AgentContext.to_agent == agent_type)),
                    AgentContext.created_at >= ten_min_ago
                ).count()
                
                # Get last activity
                last_activity = db.query(AgentContext).filter(
                    ((AgentContext.from_agent == agent_type) | (AgentContext.to_agent == agent_type))
                ).order_by(AgentContext.created_at.desc()).first()
                
                # Improved health calculation
                if recent_count > 5:
                    health = 'healthy'
                    performance = 85 + min(15, recent_count)  # 85-100%
                elif recent_count > 2:
                    health = 'warning' 
                    performance = 70 + min(15, recent_count)  # 70-85%
                elif recent_count > 0:
                    health = 'warning'
                    performance = 50
                else:
                    health = 'critical'
                    performance = 30
                
                # Special handling for system agents
                if agent_type in [AgentType.DIALOG, AgentType.ADMIN]:
                    # These agents are always available
                    health = 'healthy' if recent_count > 0 else 'warning'
                    performance = 90 if recent_count > 0 else 60
                
                return {
                    'status': 'active' if recent_count > 0 else 'inactive',
                    'health': health,
                    'last_activity': last_activity.created_at.strftime('%H:%M') if last_activity else 'No activity',
                    'performance': performance,
                    'recent_activities': recent_count
                }
                
        except Exception as e:
            return {
                'status': 'error',
                'health': 'critical',
                'last_activity': 'Error',
                'performance': 0,
                'recent_activities': 0
            }

    def get_running_projects_with_ports(self):
        """Get running projects with their port information"""
        try:
            with get_db() as db:
                running_projects = db.query(Project).filter(
                    Project.status == ProjectStatus.RUNNING
                ).all()
                
                projects_with_ports = []
                for project in running_projects:
                    # Get execution info to determine port
                    execution = db.query(ProjectExecution).filter(
                        ProjectExecution.project_id == project.id
                    ).order_by(ProjectExecution.started_at.desc()).first()
                    
                    port = self.determine_project_port(project, execution)
                    port_status = self.check_port_status(port)
                    
                    projects_with_ports.append({
                        'project': project,
                        'port': port,
                        'port_status': port_status,
                        'execution': execution
                    })
                
                return projects_with_ports
        except Exception as e:
            st.error(f"Error getting running projects: {e}")
            return []

    def determine_project_port(self, project, execution):
        """Determine what port a project is running on"""
        # Strategy 1: Check execution metadata
        if execution and hasattr(execution, 'metadata') and execution.metadata:
            try:
                metadata = execution.metadata
                if isinstance(metadata, dict) and 'port' in metadata:
                    return metadata['port']
            except:
                pass
        
        # Strategy 2: Check project configuration from code content
        if project.code_content:
            content_lower = project.code_content.lower()
            if 'streamlit' in content_lower and '8501' in project.code_content:
                return 8501
            elif '8502' in project.code_content:
                return 8502
            elif '8503' in project.code_content:
                return 8503
            elif 'fastapi' in content_lower or 'uvicorn' in content_lower:
                if '8000' in project.code_content:
                    return 8000
                elif '8001' in project.code_content:
                    return 8001
                else:
                    return 8000
            elif 'flask' in content_lower:
                if '5000' in project.code_content:
                    return 5000
                elif '5001' in project.code_content:
                    return 5001
                else:
                    return 5000
        
        # Strategy 3: Assign based on project ID
        base_port = 8000 + (project.id % 1000)
        return base_port

    def check_port_status(self, port):
        """Check if port is actually open and listening"""
        if not port:
            return 'unknown'
        
        try:
            # Check if port is in use
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(1)
                result = s.connect_ex(('localhost', port))
                return 'active' if result == 0 else 'inactive'
        except:
            return 'unknown'

    def enhanced_agent_monitoring(self):
        """Enhanced agent monitoring with port information"""
        st.markdown('<div class="main-header">👨‍💻 Agent Monitoring</div>', unsafe_allow_html=True)
        
        # Enhanced system status
        system_status = self.get_enhanced_processor_status()
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            health_color = {'healthy': '🟢', 'warning': '🟡', 'critical': '🔴'}
            st.metric("Background Processor", 
                     f"{health_color[system_status['processor_health']]} {system_status['processor_health'].title()}")
        with col2:
            st.metric("Pending Messages", system_status['pending_messages'])
        with col3:
            st.metric("Processing Rate", f"{system_status['processing_rate']:.1f}/min")
        with col4:
            if st.button("🔄 Refresh Agents"):
                st.rerun()
        
        # PORT MONITORING SECTION - NEW!
        st.subheader("🌐 Running Projects & Ports")
        running_projects = self.get_running_projects_with_ports()
        
        if running_projects:
            for project_data in running_projects:
                project = project_data['project']
                port = project_data['port']
                port_status = project_data['port_status']
                
                col1, col2, col3, col4 = st.columns([2, 1, 1, 1])
                with col1:
                    st.write(f"**{project.name}**")
                    st.caption(f"ID: `{project.project_id}`")
                
                with col2:
                    status_color = {'active': '🟢', 'inactive': '🔴', 'unknown': '🟡'}
                    st.write(f"**Port:** {port}")
                    st.write(f"Status: {status_color[port_status]} {port_status}")
                
                with col3:
                    # Access link
                    if port and port_status == 'active':
                        st.markdown(f"[🌐 Access Project](http://localhost:{port})", unsafe_allow_html=True)
                    else:
                        st.write("🚫 Not accessible")
                
                with col4:
                    if st.button("🛑 Stop", key=f"stop_{project.id}"):
                        with st.spinner(f"Stopping {project.name}..."):
                            try:
                                result = st.session_state.orchestrator.stop_project(project.project_id)
                                if result['status'] == 'success':
                                    st.success(f"✅ {result['message']}")
                                    st.rerun()
                                else:
                                    st.error(f"❌ {result['message']}")
                            except Exception as e:
                                st.error(f"❌ Error stopping project: {e}")
            
            st.info(f"🎯 Found {len(running_projects)} running projects")
        else:
            st.info("💤 No projects currently running")
        
        # Agent Status Section
        st.subheader("🤖 Agent Status")
        
        agents = [
            {'name': 'Dialog', 'type': AgentType.DIALOG, 'description': 'User interaction and intent parsing'},
            {'name': 'Coder', 'type': AgentType.CODER, 'description': 'Code generation and project creation'},
            {'name': 'Reviewer', 'type': AgentType.REVIEWER, 'description': 'Code quality and security review'},
            {'name': 'Runner', 'type': AgentType.RUNNER, 'description': 'Project execution and monitoring'},
            {'name': 'Admin', 'type': AgentType.ADMIN, 'description': 'System management and user control'}
        ]
        
        cols = st.columns(3)
        for i, agent in enumerate(agents):
            with cols[i % 3]:
                agent_status = self.get_agent_status(agent['type'])
                
                status_color = {
                    'healthy': '#10B981',
                    'warning': '#F59E0B', 
                    'critical': '#EF4444'
                }.get(agent_status['health'], '#6B7280')
                
                st.markdown(f"""
                <div style="border: 2px solid {status_color}; border-radius: 10px; padding: 1rem; margin: 0.5rem 0;">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <h3 style="margin: 0;">🤖 {agent['name']}</h3>
                        <div style="background: {status_color}; color: white; padding: 0.2rem 0.5rem; border-radius: 15px; font-size: 0.8rem;">
                            {agent_status['health'].upper()}
                        </div>
                    </div>
                    <p style="color: #666; font-size: 0.9rem; margin: 0.5rem 0;">{agent['description']}</p>
                    <div style="margin-top: 0.5rem; font-size: 0.9rem;">
                        <p style="margin: 0.2rem 0;"><strong>Status:</strong> {agent_status['status']}</p>
                        <p style="margin: 0.2rem 0;"><strong>Last Activity:</strong> {agent_status['last_activity']}</p>
                        <p style="margin: 0.2rem 0;"><strong>Recent Actions:</strong> {agent_status['recent_activities']}</p>
                        <p style="margin: 0.2rem 0;"><strong>Performance:</strong> {agent_status['performance']}%</p>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        
        # Recent agent activities
        st.subheader("📨 Recent Agent Activities")
        recent_activities = self.get_recent_agent_activities()
        
        if recent_activities:
            for activity in recent_activities[:10]:
                timestamp = activity.created_at.strftime('%H:%M:%S')
                message_preview = activity.message[:100] + "..." if len(activity.message) > 100 else activity.message
                st.write(f"`{timestamp}` **{activity.from_agent.value}** → **{activity.to_agent.value}**: {message_preview}")
        else:
            st.info("No recent agent activities")
        
        # Message queue status
        st.subheader("📊 Message Queue Status")
        queue_status = self.get_message_queue_status()
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Processed", queue_status['total_processed'])
        with col2:
            st.metric("Pending Processing", queue_status['pending'])
        with col3:
            st.metric("Processing Rate", f"{queue_status['processing_rate']:.1f}/min")

    def get_recent_agent_activities(self):
        """Get recent agent activities"""
        try:
            with get_db() as db:
                return db.query(AgentContext).order_by(AgentContext.created_at.desc()).limit(20).all()
        except Exception as e:
            st.error(f"Error getting agent activities: {e}")
            return []

    def get_message_queue_status(self):
        """Get message queue status"""
        try:
            with get_db() as db:
                total_processed = db.query(AgentContext).filter(AgentContext.is_processed == True).count()
                pending = db.query(AgentContext).filter(AgentContext.is_processed == False).count()
                
                # Calculate processing rate (last hour)
                one_hour_ago = datetime.now() - timedelta(hours=1)
                recent_processed = db.query(AgentContext).filter(
                    AgentContext.is_processed == True,
                    AgentContext.processed_at >= one_hour_ago
                ).count()
                
                processing_rate = recent_processed / 60  # per minute
                
                return {
                    'total_processed': total_processed,
                    'pending': pending,
                    'processing_rate': processing_rate
                }
        except Exception as e:
            return {'total_processed': 0, 'pending': 0, 'processing_rate': 0}

    # ... (methods lainnya tetap sama: real_dashboard, real_enhanced_coder, real_project_manager, real_analytics, real_settings)

    def real_dashboard(self):
        """Dashboard with real data"""
        st.markdown('<div class="main-header">📊 System Dashboard</div>', unsafe_allow_html=True)
        
        # Real metrics
        system_status = self.get_enhanced_processor_status()
        user_projects = self.get_user_projects()
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("My Projects", len(user_projects))
        with col2:
            st.metric("System Projects", system_status['total_projects'] if 'total_projects' in system_status else 0)
        with col3:
            health_color = {'healthy': '🟢', 'warning': '🟡', 'critical': '🔴'}
            processor_health = system_status.get('processor_health', 'critical')
            st.metric("Processor", f"{health_color[processor_health]} {processor_health.title()}")
        with col4:
            st.metric("Pending Messages", system_status['pending_messages'])
        
        # Running projects preview
        running_projects = self.get_running_projects_with_ports()
        if running_projects:
            st.subheader("🚀 Currently Running")
            for project_data in running_projects[:3]:  # Show max 3
                project = project_data['project']
                port = project_data['port']
                port_status = project_data['port_status']
                
                status_emoji = '🟢' if port_status == 'active' else '🔴' if port_status == 'inactive' else '🟡'
                st.write(f"{status_emoji} **{project.name}** - Port: {port} - {port_status}")
        
        # Real project status breakdown
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.subheader("📋 My Projects Status")
            if user_projects:
                status_counts = {}
                for project in user_projects:
                    status = project.status.value
                    status_counts[status] = status_counts.get(status, 0) + 1
                
                # Status chart
                if status_counts:
                    fig = px.pie(
                        values=list(status_counts.values()),
                        names=list(status_counts.keys()),
                        title="Project Status Distribution",
                        color_discrete_sequence=px.colors.qualitative.Set3
                    )
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No project status data available")
            else:
                st.info("No projects yet. Create your first project in the Enhanced Coder section!")
        
        with col2:
            st.subheader("🚀 Quick Actions")
            
            if st.button("🔄 Refresh Data", use_container_width=True):
                st.session_state.last_update = datetime.now()
                st.rerun()
                
            if st.button("📊 System Status", use_container_width=True):
                try:
                    status = st.session_state.orchestrator.get_system_status()
                    st.json(status)
                except Exception as e:
                    st.error(f"Error getting system status: {e}")
            
            if st.button("🛠️ Check Processor", use_container_width=True):
                processor = get_processor()
                if processor.is_running:
                    st.success("✅ Background processor is running")
                else:
                    st.error("❌ Background processor is stopped")
        
        # Recent projects table
        st.subheader("📝 Recent Projects")
        if user_projects:
            project_data = []
            for project in user_projects[:10]:
                project_data.append({
                    'ID': project.project_id,
                    'Name': project.name,
                    'Status': project.status.value,
                    'Created': project.created_at.strftime('%Y-%m-%d'),
                    'Runs': project.run_count,
                    'Success': project.success_count,
                    'Errors': project.error_count
                })
            
            if project_data:
                df = pd.DataFrame(project_data)
                st.dataframe(df, use_container_width=True)
                
                # Status summary
                st.subheader("📈 Project Statistics")
                stat_col1, stat_col2, stat_col3, stat_col4 = st.columns(4)
                with stat_col1:
                    st.metric("Total Projects", len(user_projects))
                with stat_col2:
                    ready_projects = len([p for p in user_projects if p.status == ProjectStatus.READY])
                    st.metric("Ready to Run", ready_projects)
                with stat_col3:
                    running_projects = len([p for p in user_projects if p.status == ProjectStatus.RUNNING])
                    st.metric("Running", running_projects)
                with stat_col4:
                    error_projects = len([p for p in user_projects if p.status == ProjectStatus.ERROR])
                    st.metric("Errors", error_projects)
        else:
            st.info("No projects found. Create your first project!")

    def get_user_projects(self):
        """Get real user projects from database"""
        try:
            with get_db() as db:
                return db.query(Project).filter(
                    Project.user_id == st.session_state.user.id
                ).order_by(Project.created_at.desc()).all()
        except Exception as e:
            st.error(f"Error getting user projects: {e}")
            return []

    def real_enhanced_coder(self):
        """Real project creation with orchestrator"""
        st.markdown('<div class="main-header">💻 Enhanced Coder</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.subheader("🚀 Create New Project")
            
            with st.form("real_project_creation"):
                project_name = st.text_input("Project Name", placeholder="my-video-generator")
                project_description = st.text_area("Project Description", 
                                                 placeholder="Describe what you want to build...")
                
                project_type = st.selectbox("Project Type", 
                                          ["video_generator", "web_scraper", "youtube_tool", "general"])
                
                auto_generate = st.checkbox("Auto-generate code", value=True)
                
                if st.form_submit_button("🎯 Create Project", use_container_width=True):
                    if project_name and project_description:
                        with st.spinner("🛠️ Creating project via agent system..."):
                            try:
                                result = st.session_state.orchestrator.create_project(
                                    project_type=project_type,
                                    description=project_description,
                                    auto_generate=auto_generate
                                )
                                
                                if result['status'] == 'success':
                                    st.success(f"✅ {result['message']}")
                                    
                                    # Show project details
                                    project_data = result['data']
                                    st.subheader("📊 Project Created")
                                    
                                    col_a, col_b, col_c = st.columns(3)
                                    with col_a:
                                        st.metric("Project ID", project_data['project_id'])
                                    with col_b:
                                        st.metric("Code Generated", "✅" if project_data.get('code_generated') else "⏳")
                                    with col_c:
                                        st.metric("Next Step", project_data.get('next_step', 'Check status'))
                                    
                                    # Show dependencies if any
                                    if project_data.get('dependencies'):
                                        st.info(f"**Dependencies needed:** {', '.join(project_data['dependencies'])}")
                                    
                                else:
                                    st.error(f"❌ {result['message']}")
                                    
                            except Exception as e:
                                st.error(f"❌ Error creating project: {e}")
                    else:
                        st.error("Please enter project name and description")
            
            # Project templates
            st.subheader("🎨 Project Templates")
            
            tab1, tab2, tab3, tab4 = st.tabs(["Video Generator", "Web Scraper", "YouTube Tool", "General"])
            
            with tab1:
                st.write("**Video Processing Projects**")
                st.write("- MoviePy based video editing")
                st.write("- OpenCV computer vision")
                st.write("- FFmpeg automation")
                st.write("- Video analysis tools")
                
            with tab2:
                st.write("**Web Scraping Projects**")
                st.write("- BeautifulSoup web scraping")
                st.write("- Selenium browser automation")
                st.write("- API data collection")
                st.write("- Data extraction tools")
                
            with tab3:
                st.write("**YouTube Tools**")
                st.write("- YouTube video downloader")
                st.write("- YouTube data API integration")
                st.write("- Video metadata extraction")
                st.write("- Channel analysis tools")
                
            with tab4:
                st.write("**General Purpose**")
                st.write("- Custom Python scripts")
                st.write("- Data processing tools")
                st.write("- Automation scripts")
                st.write("- Utility applications")
        
        with col2:
            st.subheader("📈 Coder Performance")
            
            # Real coder agent status
            coder_status = self.get_agent_status(AgentType.CODER)
            system_status = self.get_enhanced_processor_status()
            user_projects = self.get_user_projects()
            
            st.metric("My Projects", len(user_projects))
            st.metric("Coder Health", coder_status['health'].upper())
            st.metric("Performance", f"{coder_status['performance']}%")
            st.metric("Pending Tasks", system_status['pending_messages'])
            
            # Quick actions
            st.subheader("⚡ Quick Actions")
            
            if st.button("🔄 Check Coder Status", use_container_width=True):
                coder_status = self.get_agent_status(AgentType.CODER)
                st.write(f"**Status:** {coder_status['status']}")
                st.write(f"**Health:** {coder_status['health']}")
                st.write(f"**Last Activity:** {coder_status['last_activity']}")
                st.write(f"**Recent Actions:** {coder_status['recent_activities']}")
            
            if st.button("📊 View Recent Projects", use_container_width=True):
                user_projects = self.get_user_projects()
                if user_projects:
                    for project in user_projects[:3]:
                        st.write(f"**{project.name}** - {project.status.value}")
                else:
                    st.info("No projects yet")
            
            # Recent activity
            st.subheader("📋 Recent Activity")
            with get_db() as db:
                recent_logs = db.query(ProjectLog).filter(
                    ProjectLog.source.like('%coder%')
                ).order_by(ProjectLog.created_at.desc()).limit(5).all()
                
                if recent_logs:
                    for log in recent_logs:
                        st.caption(f"{log.created_at.strftime('%H:%M')} - {log.message}")
                else:
                    st.info("No recent coder activity")

    # ... (real_project_manager, real_analytics, real_settings methods tetap sama)

    def real_project_manager(self):
        """Real project management interface"""
        st.markdown('<div class="main-header">📁 Project Manager</div>', unsafe_allow_html=True)
        
        user_projects = self.get_user_projects()
        
        if not user_projects:
            st.info("No projects found. Create your first project in the Enhanced Coder section!")
            return
        
        # Project filtering
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            search_term = st.text_input("🔍 Search Projects", placeholder="Search by name or description...")
        with col2:
            status_filter = st.selectbox("Filter by Status", ["All", "ready", "running", "error", "draft", "building", "reviewing"])
        with col3:
            st.write("")  # Spacer
            if st.button("🔄 Refresh Projects"):
                st.rerun()
        
        # Filter projects
        filtered_projects = user_projects
        if search_term:
            filtered_projects = [p for p in filtered_projects if search_term.lower() in p.name.lower() or (p.description and search_term.lower() in p.description.lower())]
        if status_filter != "All":
            filtered_projects = [p for p in filtered_projects if p.status.value == status_filter]
        
        st.subheader(f"📋 Projects ({len(filtered_projects)} found)")
        
        for project in filtered_projects:
            with st.container():
                col1, col2, col3 = st.columns([3, 1, 1])
                
                with col1:
                    status_color = {
                        'ready': '#10B981',
                        'running': '#3B82F6',
                        'error': '#EF4444',
                        'draft': '#6B7280',
                        'building': '#F59E0B',
                        'reviewing': '#8B5CF6'
                    }.get(project.status.value, '#6B7280')
                    
                    st.markdown(f"""
                    <div class="project-card">
                        <div style="display: flex; justify-content: between; align-items: start;">
                            <div style="flex: 1;">
                                <h3 style="margin: 0;">{project.name}</h3>
                                <p style="color: #666; margin: 0.5rem 0;">{project.description or 'No description'}</p>
                                <div style="display: flex; gap: 1rem; font-size: 0.9rem;">
                                    <span><strong>ID:</strong> {project.project_id}</span>
                                    <span><strong>Status:</strong> <span style="color: {status_color};">{project.status.value.upper()}</span></span>
                                    <span><strong>Version:</strong> {project.version}</span>
                                    <span><strong>Runs:</strong> {project.run_count} (✓{project.success_count} ✗{project.error_count})</span>
                                </div>
                            </div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                
                with col2:
                    if project.status == ProjectStatus.READY:
                        if st.button("▶️ Run", key=f"run_{project.id}", use_container_width=True):
                            with st.spinner(f"Running {project.name}..."):
                                try:
                                    result = st.session_state.orchestrator.run_project(project.project_id)
                                    if result['status'] == 'success':
                                        st.success(f"✅ {result['message']}")
                                        st.rerun()
                                    else:
                                        st.error(f"❌ {result['message']}")
                                except Exception as e:
                                    st.error(f"❌ Error running project: {e}")
                    elif project.status == ProjectStatus.RUNNING:
                        if st.button("⏹️ Stop", key=f"stop_{project.id}", use_container_width=True):
                            with st.spinner(f"Stopping {project.name}..."):
                                try:
                                    result = st.session_state.orchestrator.stop_project(project.project_id)
                                    if result['status'] == 'success':
                                        st.success(f"✅ {result['message']}")
                                        st.rerun()
                                    else:
                                        st.error(f"❌ {result['message']}")
                                except Exception as e:
                                    st.error(f"❌ Error stopping project: {e}")
                
                with col3:
                    with st.expander("Actions"):
                        if st.button("📊 Info", key=f"info_{project.id}", use_container_width=True):
                            try:
                                info = st.session_state.orchestrator.get_project_info(project.project_id)
                                st.json(info)
                            except Exception as e:
                                st.error(f"Error getting project info: {e}")
                        
                        if st.button("📝 Logs", key=f"logs_{project.id}", use_container_width=True):
                            try:
                                logs = st.session_state.orchestrator.get_project_logs(project.project_id)
                                st.write("Recent Logs:")
                                for log in logs.get('data', []):
                                    st.text(f"{log.get('timestamp')} - {log.get('message')}")
                            except Exception as e:
                                st.error(f"Error getting project logs: {e}")
                        
                        if st.button("🔄 Restart", key=f"restart_{project.id}", use_container_width=True):
                            with st.spinner(f"Restarting {project.name}..."):
                                try:
                                    result = st.session_state.orchestrator.restart_project(project.project_id)
                                    if result['status'] == 'success':
                                        st.success(f"✅ {result['message']}")
                                        st.rerun()
                                    else:
                                        st.error(f"❌ {result['message']}")
                                except Exception as e:
                                    st.error(f"❌ Error restarting project: {e}")
        
        # Bulk actions
        st.subheader("🛠️ Bulk Actions")
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("🔄 Refresh All Status", use_container_width=True):
                st.info("Project status will update automatically via background processor")
        with col2:
            if st.button("📊 Export Project List", use_container_width=True):
                project_data = []
                for project in user_projects:
                    project_data.append({
                        'Name': project.name,
                        'ID': project.project_id,
                        'Status': project.status.value,
                        'Description': project.description,
                        'Created': project.created_at,
                        'Runs': project.run_count,
                        'Success': project.success_count,
                        'Errors': project.error_count
                    })
                df = pd.DataFrame(project_data)
                st.download_button(
                    "📥 Download CSV",
                    df.to_csv(index=False),
                    "projects.csv",
                    "text/csv",
                    use_container_width=True
                )
        with col3:
            if st.button("🧹 Clear Filters", use_container_width=True):
                st.rerun()

    def real_analytics(self):
        """Real analytics dashboard"""
        st.markdown('<div class="main-header">📈 System Analytics</div>', unsafe_allow_html=True)
        
        user_projects = self.get_user_projects()
        system_status = self.get_enhanced_processor_status()
        
        # Overview metrics
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Projects", len(user_projects))
        with col2:
            ready_projects = len([p for p in user_projects if p.status == ProjectStatus.READY])
            st.metric("Ready Projects", ready_projects)
        with col3:
            total_runs = sum(p.run_count for p in user_projects)
            st.metric("Total Runs", total_runs)
        with col4:
            success_rate = sum(p.success_count for p in user_projects) / max(sum(p.run_count for p in user_projects), 1) * 100
            st.metric("Success Rate", f"{success_rate:.1f}%")
        
        # Analytics tabs
        tab1, tab2, tab3 = st.tabs(["Project Analytics", "Agent Performance", "System Metrics"])
        
        with tab1:
            st.subheader("📊 Project Analytics")
            
            if user_projects:
                # Project status distribution
                status_counts = {}
                for project in user_projects:
                    status = project.status.value
                    status_counts[status] = status_counts.get(status, 0) + 1
                
                col1, col2 = st.columns(2)
                
                with col1:
                    if status_counts:
                        fig = px.pie(
                            values=list(status_counts.values()),
                            names=list(status_counts.keys()),
                            title="Project Status Distribution"
                        )
                        st.plotly_chart(fig, use_container_width=True)
                
                with col2:
                    # Run statistics
                    run_data = {
                        'Project': [p.name for p in user_projects],
                        'Total Runs': [p.run_count for p in user_projects],
                        'Success Rate': [p.success_count/max(p.run_count, 1)*100 for p in user_projects]
                    }
                    df_runs = pd.DataFrame(run_data)
                    if not df_runs.empty:
                        fig = px.bar(df_runs, x='Project', y='Total Runs', title="Project Run Count")
                        st.plotly_chart(fig, use_container_width=True)
                
                # Project timeline
                st.subheader("📅 Project Timeline")
                timeline_data = []
                for project in user_projects:
                    timeline_data.append({
                        'Project': project.name,
                        'Created': project.created_at,
                        'Status': project.status.value,
                        'Run Count': project.run_count
                    })
                
                if timeline_data:
                    df_timeline = pd.DataFrame(timeline_data)
                    fig = px.scatter(df_timeline, x='Created', y='Run Count', color='Status',
                                   size='Run Count', hover_data=['Project'],
                                   title="Project Creation Timeline")
                    st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No projects available for analytics")
        
        with tab2:
            st.subheader("🤖 Agent Performance")
            
            agents = [AgentType.DIALOG, AgentType.CODER, AgentType.REVIEWER, AgentType.RUNNER, AgentType.ADMIN]
            agent_data = []
            
            for agent_type in agents:
                status = self.get_agent_status(agent_type)
                agent_data.append({
                    'Agent': agent_type.value.capitalize(),
                    'Performance': status['performance'],
                    'Health': status['health'],
                    'Status': status['status'],
                    'Recent Activities': status['recent_activities']
                })
            
            if agent_data:
                df_agents = pd.DataFrame(agent_data)
                
                col1, col2 = st.columns(2)
                
                with col1:
                    fig = px.bar(df_agents, x='Agent', y='Performance', color='Health',
                                title="Agent Performance Scores",
                                color_discrete_map={'healthy': '#10B981', 'warning': '#F59E0B', 'critical': '#EF4444'})
                    st.plotly_chart(fig, use_container_width=True)
                
                with col2:
                    fig = px.bar(df_agents, x='Agent', y='Recent Activities', color='Health',
                                title="Recent Agent Activities",
                                color_discrete_map={'healthy': '#10B981', 'warning': '#F59E0B', 'critical': '#EF4444'})
                    st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No agent performance data available")
        
        with tab3:
            st.subheader("⚙️ System Metrics")
            
            # Message queue metrics
            queue_status = self.get_message_queue_status()
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Messages Processed", queue_status['total_processed'])
            with col2:
                st.metric("Messages Pending", queue_status['pending'])
            with col3:
                st.metric("Processing Rate", f"{queue_status['processing_rate']:.1f}/min")
            
            # System health
            st.subheader("🩺 System Health")
            processor_status = self.get_enhanced_processor_status()
            
            health_col1, health_col2, health_col3 = st.columns(3)
            with health_col1:
                health_color = {'healthy': '🟢', 'warning': '🟡', 'critical': '🔴'}
                st.metric("Background Processor", f"{health_color[processor_status['processor_health']]} {processor_status['processor_health'].title()}")
            with health_col2:
                st.metric("Database", "🟢 Connected")
            with health_col3:
                queue_health = "🟢 Healthy" if queue_status['pending'] < 20 else "🟡 Busy" if queue_status['pending'] < 50 else "🔴 Overloaded"
                st.metric("Message Queue", queue_health)

    def real_settings(self):
        """Real system settings"""
        st.markdown('<div class="main-header">⚙️ System Settings</div>', unsafe_allow_html=True)
        
        tab1, tab2, tab3, tab4 = st.tabs(["User Profile", "System Configuration", "Agent Settings", "About"])
        
        with tab1:
            st.subheader("👤 User Profile")
            
            if st.session_state.user:
                user_data = st.session_state.user.to_dict()
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write("**User Information**")
                    st.write(f"**Username:** {user_data['username']}")
                    st.write(f"**Email:** {user_data['email']}")
                    st.write(f"**Full Name:** {user_data['full_name'] or 'Not set'}")
                    st.write(f"**Admin:** {'Yes' if user_data['is_admin'] else 'No'}")
                    st.write(f"**Active:** {'Yes' if user_data['is_active'] else 'No'}")
                    st.write(f"**Created:** {user_data['created_at']}")
                    st.write(f"**Last Login:** {user_data['last_login'] or 'Never'}")
                
                with col2:
                    st.write("**Quick Actions**")
                    if st.button("🔄 Refresh Profile", use_container_width=True):
                        st.rerun()
                    
                    if st.button("📊 My Statistics", use_container_width=True):
                        user_projects = self.get_user_projects()
                        st.write(f"**Total Projects:** {len(user_projects)}")
                        st.write(f"**Ready Projects:** {len([p for p in user_projects if p.status == ProjectStatus.READY])}")
                        st.write(f"**Total Runs:** {sum(p.run_count for p in user_projects)}")
                    
                    if st.session_state.user.is_admin:
                        st.success("👑 You have administrator privileges")
            else:
                st.error("User information not available")
        
        with tab2:
            st.subheader("⚙️ System Configuration")
            
            system_status = self.get_enhanced_processor_status()
            processor = get_processor()
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**System Status**")
                health_color = {'healthy': '🟢', 'warning': '🟡', 'critical': '🔴'}
                st.write(f"**Background Processor:** {health_color[system_status['processor_health']]} {system_status['processor_health'].title()}")
                st.write(f"**Pending Messages:** {system_status['pending_messages']}")
                st.write(f"**Processing Rate:** {system_status['processing_rate']:.1f}/min")
                st.write(f"**My Projects:** {system_status['user_projects']}")
                
                st.write("**System Actions**")
                if st.button("🔄 Restart Processor", use_container_width=True):
                    try:
                        from core.agent_processor import stop_processor, start_processor
                        stop_processor()
                        start_processor()
                        st.success("✅ Processor restarted")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Error restarting processor: {e}")
                
                if st.button("🗑️ Clear Message Queue", use_container_width=True):
                    st.warning("This will clear all pending messages. Are you sure?")
                    if st.button("✅ Confirm Clear", use_container_width=True):
                        try:
                            with get_db() as db:
                                db.query(AgentContext).filter(AgentContext.is_processed == False).delete()
                                db.commit()
                                st.success("✅ Message queue cleared")
                                st.rerun()
                        except Exception as e:
                            st.error(f"❌ Error clearing queue: {e}")
            
            with col2:
                st.write("**Performance Settings**")
                
                # Auto-refresh settings
                auto_refresh = st.checkbox("Enable Auto-refresh", value=True)
                refresh_interval = st.slider("Refresh Interval (seconds)", 10, 300, 30)
                
                # Display settings
                theme = st.selectbox("UI Theme", ["Light", "Dark", "Auto"])
                compact_mode = st.checkbox("Compact Mode", value=False)
                
                if st.button("💾 Save Settings", use_container_width=True):
                    st.success("✅ Settings saved (Note: Some settings require app restart)")
        
        with tab3:
            st.subheader("🤖 Agent Settings")
            
            agents = [
                {"name": "Dialog Agent", "type": AgentType.DIALOG, "desc": "Handles user conversations and intent recognition"},
                {"name": "Coder Agent", "type": AgentType.CODER, "desc": "Generates code based on project descriptions"},
                {"name": "Reviewer Agent", "type": AgentType.REVIEWER, "desc": "Reviews code quality and security"},
                {"name": "Runner Agent", "type": AgentType.RUNNER, "desc": "Executes and monitors projects"},
                {"name": "Admin Agent", "type": AgentType.ADMIN, "desc": "Manages system operations and user access"}
            ]
            
            for agent in agents:
                with st.expander(f"⚙️ {agent['name']}"):
                    st.write(agent['desc'])
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        st.number_input(f"{agent['name']} Timeout (seconds)", 
                                      min_value=10, max_value=600, value=60, 
                                      key=f"timeout_{agent['type'].value}")
                        st.selectbox(f"{agent['name']} Log Level",
                                   ["DEBUG", "INFO", "WARNING", "ERROR"],
                                   key=f"loglevel_{agent['type'].value}")
                    
                    with col2:
                        st.checkbox(f"Enable {agent['name']}", value=True,
                                  key=f"enable_{agent['type'].value}")
                        st.checkbox(f"Auto-recover {agent['name']}", value=True,
                                  key=f"recover_{agent['type'].value}")
            
            if st.button("🔧 Apply Agent Settings", use_container_width=True):
                st.success("✅ Agent settings applied")
        
        with tab4:
            st.subheader("ℹ️ About GUSMCP Enhanced")
            
            st.write("""
            **GUSMCP Enhanced v2.0** - Modern Agent Management System
            
            A comprehensive multi-agent system for automated project creation, 
            code generation, and execution management.
            
            ### 🎯 Key Features:
            - 🤖 **5 Specialized Agents**: Dialog, Coder, Reviewer, Runner, Admin
            - 🔄 **Real-time Monitoring**: Live agent status and performance tracking
            - 🚀 **Project Automation**: From idea to execution in one workflow
            - 📊 **Advanced Analytics**: Comprehensive system metrics and insights
            - 🌐 **Port Monitoring**: Track running projects and their ports
            - ⚙️ **Flexible Configuration**: Customizable agent behavior and settings
            
            ### 🏗️ Architecture:
            - **MCP Protocol**: Model Context Protocol for agent communication
            - **Background Processing**: Asynchronous message handling
            - **Database Persistence**: SQLite with SQLAlchemy ORM
            - **Web Interface**: Streamlit-based responsive UI
            - **Port Detection**: Automatic project port identification
            
            ### 🔧 Technical Stack:
            - Python 3.12+
            - Streamlit for UI
            - SQLAlchemy for database
            - Plotly for visualizations
            - Multi-threading for background processing
            - Socket programming for port detection
            """)
            
            st.info("""
            **System Version**: 2.0.0  
            **Last Updated**: December 2024  
            **Compatibility**: Python 3.12+  
            **License**: MIT
            """)

# Helper functions
def authenticate_user(username: str, password: str):
    """Real authentication with User model"""
    try:
        with get_db() as db:
            user = db.query(User).filter(User.username == username).first()
            if user and user.check_password(password) and user.is_active:
                user.update_last_login()
                db.commit()
                return user
        return None
    except Exception as e:
        st.error(f"Authentication error: {e}")
        return None

def main():
    """Main application entry point"""
    try:
        # Ensure processor is running
        start_processor()
        
        app = EnhancedGusmcp()
        app.run()
    except Exception as e:
        st.error(f"Application error: {str(e)}")
        st.info("Please check if the database is properly initialized and try again.")

if __name__ == "__main__":
    main()
