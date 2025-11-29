"""
GUSMCP ENHANCED v2.0 - Modern Management System
Compatible with existing GusMCP architecture
"""

import streamlit as st
import pandas as pd
import numpy as np
import sqlite3
import os
import sys
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Enhanced App Configuration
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
</style>
""", unsafe_allow_html=True)

class EnhancedGusmcp:
    def __init__(self):
        self.setup_session_state()
        self.setup_agent_monitoring()
    
    def setup_session_state(self):
        """Initialize session state"""
        if 'authenticated' not in st.session_state:
            st.session_state.authenticated = False
        if 'user' not in st.session_state:
            st.session_state.user = None
        if 'agent_status' not in st.session_state:
            st.session_state.agent_status = {}
        if 'projects' not in st.session_state:
            st.session_state.projects = []
        if 'current_view' not in st.session_state:
            st.session_state.current_view = "dashboard"
    
    def setup_agent_monitoring(self):
        """Setup initial agent monitoring data"""
        if not st.session_state.agent_status:
            st.session_state.agent_status = {
                'admin': {
                    'status': 'running',
                    'health': 'healthy',
                    'last_activity': datetime.now(),
                    'performance': 95,
                    'issues': [],
                    'resources': {'cpu': 23, 'memory': 45, 'disk': 12}
                },
                'coder': {
                    'status': 'running',
                    'health': 'warning', 
                    'last_activity': datetime.now() - timedelta(minutes=5),
                    'performance': 78,
                    'issues': ['High memory usage', 'Slow response'],
                    'resources': {'cpu': 65, 'memory': 85, 'disk': 23}
                },
                'reviewer': {
                    'status': 'running',
                    'health': 'healthy',
                    'last_activity': datetime.now() - timedelta(minutes=2),
                    'performance': 88,
                    'issues': [],
                    'resources': {'cpu': 34, 'memory': 42, 'disk': 15}
                },
                'runner': {
                    'status': 'stopped',
                    'health': 'critical',
                    'last_activity': datetime.now() - timedelta(hours=1),
                    'performance': 0,
                    'issues': ['Agent not responding', 'Connection timeout'],
                    'resources': {'cpu': 0, 'memory': 0, 'disk': 0}
                },
                'dialog': {
                    'status': 'running',
                    'health': 'healthy',
                    'last_activity': datetime.now(),
                    'performance': 92,
                    'issues': [],
                    'resources': {'cpu': 28, 'memory': 38, 'disk': 18}
                }
            }
    
    def run(self):
        """Main application runner"""
        if not st.session_state.authenticated:
            self.show_login()
        else:
            self.main_app()
    
    def show_login(self):
        """Enhanced login screen"""
        st.markdown('<div class="main-header">🚀 GUSMCP Enhanced v2.0</div>', unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            with st.container():
                st.subheader("🔐 Agent Management System")
                
                with st.form("login_form"):
                    username = st.text_input("Username", value="admin")
                    password = st.text_input("Password", type="password", value="admin123")
                    
                    if st.form_submit_button("🚀 Login", use_container_width=True):
                        if username == "admin" and password == "admin123":
                            st.session_state.authenticated = True
                            st.session_state.user = username
                            st.rerun()
                        else:
                            st.error("❌ Invalid credentials. Use admin/admin123")
                
                st.info("**Demo Credentials:**\n- Username: `admin`\n- Password: `admin123`")
    
    def main_app(self):
        """Main application interface"""
        # Sidebar
        with st.sidebar:
            st.title(f"🤖 Welcome, {st.session_state.user}!")
            st.divider()
            
            # Navigation
            menu_options = [
                "📊 Dashboard", 
                "👨‍💻 Agent Monitoring", 
                "💻 Enhanced Coder", 
                "📈 Analytics",
                "⚙️ Settings"
            ]
            
            selected_menu = st.selectbox("Navigation", menu_options)
            
            # Extract view from menu
            st.session_state.current_view = selected_menu.lower().replace("📊 ", "").replace("👨‍💻 ", "").replace("💻 ", "").replace("📈 ", "").replace("⚙️ ", "").replace(" ", "_")
            
            # Quick stats
            st.divider()
            st.subheader("System Overview")
            
            healthy_agents = sum(1 for agent in st.session_state.agent_status.values() if agent['health'] == 'healthy')
            total_agents = len(st.session_state.agent_status)
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Healthy", f"{healthy_agents}/{total_agents}")
            with col2:
                st.metric("Performance", "87%")
            
            # Logout
            st.divider()
            if st.button("🚪 Logout", use_container_width=True):
                st.session_state.authenticated = False
                st.session_state.user = None
                st.rerun()
        
        # Main content
        if st.session_state.current_view == "dashboard":
            self.dashboard()
        elif st.session_state.current_view == "agent_monitoring":
            self.agent_monitoring()
        elif st.session_state.current_view == "enhanced_coder":
            self.enhanced_coder()
        elif st.session_state.current_view == "analytics":
            self.analytics()
        else:
            self.settings()
    
    def dashboard(self):
        """Enhanced dashboard"""
        st.markdown('<div class="main-header">📊 System Dashboard</div>', unsafe_allow_html=True)
        
        # System metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total_projects = len(st.session_state.projects)
            st.metric("Total Projects", total_projects, "12")
        
        with col2:
            active_agents = sum(1 for agent in st.session_state.agent_status.values() if agent['status'] == 'running')
            st.metric("Active Agents", active_agents, f"+{active_agents}")
        
        with col3:
            avg_performance = np.mean([agent['performance'] for agent in st.session_state.agent_status.values()])
            st.metric("Avg Performance", f"{avg_performance:.1f}%", "2.1%")
        
        with col4:
            critical_issues = sum(len(agent['issues']) for agent in st.session_state.agent_status.values())
            st.metric("Active Issues", critical_issues, "-3", delta_color="inverse")
        
        # Agent status overview
        st.subheader("🤖 Agent Status Overview")
        
        cols = st.columns(5)
        agents = list(st.session_state.agent_status.keys())
        
        for i, agent_name in enumerate(agents):
            with cols[i]:
                agent = st.session_state.agent_status[agent_name]
                
                status_config = {
                    'healthy': {'emoji': '🟢', 'color': 'green'},
                    'warning': {'emoji': '🟡', 'color': 'orange'},
                    'critical': {'emoji': '🔴', 'color': 'red'}
                }
                
                config = status_config.get(agent['health'], status_config['critical'])
                
                st.markdown(f"""
                <div style="text-align: center; padding: 1rem; border: 2px solid {config['color']}; border-radius: 10px;">
                    <div style="font-size: 2rem;">{config['emoji']}</div>
                    <h3>{agent_name.title()}</h3>
                    <p><strong>Status:</strong> {agent['status']}</p>
                    <p><strong>Performance:</strong> {agent['performance']}%</p>
                </div>
                """, unsafe_allow_html=True)
        
        # Recent activity and charts
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📈 Performance Trends")
            
            # Sample performance data
            dates = pd.date_range(start='2024-01-01', periods=30, freq='D')
            performance_data = {
                'Date': dates,
                'Coder': np.random.randint(70, 95, 30),
                'Reviewer': np.random.randint(75, 92, 30),
                'Runner': np.random.randint(60, 85, 30)
            }
            df = pd.DataFrame(performance_data)
            
            fig = px.line(df, x='Date', y=['Coder', 'Reviewer', 'Runner'],
                         title="Agent Performance Over Time")
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader("🔧 System Health")
            
            # Health metrics
            health_data = {
                'Agent': list(st.session_state.agent_status.keys()),
                'Performance': [agent['performance'] for agent in st.session_state.agent_status.values()],
                'Health': [agent['health'] for agent in st.session_state.agent_status.values()]
            }
            df_health = pd.DataFrame(health_data)
            
            fig = px.bar(df_health, x='Agent', y='Performance', color='Health',
                        color_discrete_map={'healthy': '#10B981', 'warning': '#F59E0B', 'critical': '#EF4444'},
                        title="Agent Performance by Health Status")
            st.plotly_chart(fig, use_container_width=True)
    
    def agent_monitoring(self):
        """Detailed agent monitoring"""
        st.markdown('<div class="main-header">👨‍💻 Agent Monitoring</div>', unsafe_allow_html=True)
        
        for agent_name, agent_data in st.session_state.agent_status.items():
            # Determine status class
            status_class = f"status-{agent_data['health']}"
            
            with st.container():
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.markdown(f"""
                    <div class="agent-status {status_class}">
                        <h3>🤖 {agent_name.title()} Agent</h3>
                        <p><strong>Status:</strong> {agent_data['status'].title()} | 
                           <strong>Health:</strong> {agent_data['health'].title()} | 
                           <strong>Performance:</strong> {agent_data['performance']}%</p>
                        <p><strong>Last Activity:</strong> {agent_data['last_activity'].strftime('%Y-%m-%d %H:%M:%S')}</p>
                    </div>
                    """, unsafe_allow_html=True)
                
                with col2:
                    # Quick actions
                    if st.button(f"🔄 Restart", key=f"restart_{agent_name}", use_container_width=True):
                        st.success(f"Restarting {agent_name} agent...")
                    
                    if st.button(f"📊 Logs", key=f"logs_{agent_name}", use_container_width=True):
                        st.info(f"Showing logs for {agent_name} agent...")
                
                # Expandable details
                with st.expander("Detailed Metrics", expanded=False):
                    col3, col4, col5 = st.columns(3)
                    
                    with col3:
                        st.subheader("Resource Usage")
                        resources = agent_data['resources']
                        st.metric("CPU", f"{resources['cpu']}%")
                        st.metric("Memory", f"{resources['memory']}%")
                        st.metric("Disk", f"{resources['disk']}%")
                    
                    with col4:
                        st.subheader("Performance")
                        st.progress(agent_data['performance'] / 100)
                        st.write(f"Success Rate: {agent_data['performance']}%")
                        st.write(f"Response Time: {np.random.uniform(0.1, 2.0):.2f}s")
                    
                    with col5:
                        st.subheader("Issues")
                        if agent_data['issues']:
                            for issue in agent_data['issues']:
                                st.error(f"⚠️ {issue}")
                        else:
                            st.success("✅ No issues detected")
                    
                    # Action buttons
                    col6, col7, col8 = st.columns(3)
                    with col6:
                        if st.button(f"Optimize {agent_name}", key=f"opt_{agent_name}"):
                            st.info(f"Optimizing {agent_name} agent...")
                    with col7:
                        if st.button(f"Debug {agent_name}", key=f"debug_{agent_name}"):
                            st.warning(f"Starting debug session for {agent_name}...")
                    with col8:
                        if st.button(f"Update {agent_name}", key=f"update_{agent_name}"):
                            st.info(f"Updating {agent_name} agent...")
                
                st.divider()
    
    def enhanced_coder(self):
        """Enhanced coder agent interface"""
        st.markdown('<div class="main-header">💻 Enhanced Coder</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.subheader("🚀 Create New Project")
            
            with st.form("project_creation"):
                project_name = st.text_input("Project Name", placeholder="my-awesome-project")
                project_description = st.text_area("Project Description", placeholder="Describe your project...")
                
                col_a, col_b = st.columns(2)
                with col_a:
                    framework = st.selectbox("Framework", 
                        ["Streamlit", "FastAPI", "Django", "Flask", "React", "Vue"])
                    language = st.selectbox("Primary Language", 
                        ["Python", "JavaScript", "TypeScript", "Java", "Go"])
                
                with col_b:
                    database = st.selectbox("Database", 
                        ["SQLite", "PostgreSQL", "MySQL", "MongoDB", "Redis"])
                    deployment = st.selectbox("Deployment Target", 
                        ["Docker", "Kubernetes", "AWS", "GCP", "Azure", "Bare Metal"])
                
                # Advanced options
                with st.expander("Advanced Configuration"):
                    col_c, col_d = st.columns(2)
                    with col_c:
                        include_auth = st.checkbox("Authentication System", True)
                        include_api = st.checkbox("REST API", True)
                        include_ui = st.checkbox("Web Interface", True)
                    with col_d:
                        include_docs = st.checkbox("Documentation", True)
                        include_tests = st.checkbox("Test Suite", True)
                        include_ci_cd = st.checkbox("CI/CD Pipeline", False)
                
                # Generate project
                if st.form_submit_button("🎯 Generate Project", use_container_width=True):
                    if project_name:
                        with st.spinner("🛠️ Creating enhanced project structure..."):
                            time.sleep(2)  # Simulate processing
                            
                            # Create project object
                            new_project = {
                                'id': len(st.session_state.projects) + 1,
                                'name': project_name,
                                'description': project_description,
                                'framework': framework,
                                'language': language,
                                'database': database,
                                'deployment': deployment,
                                'features': {
                                    'auth': include_auth,
                                    'api': include_api,
                                    'ui': include_ui,
                                    'docs': include_docs,
                                    'tests': include_tests,
                                    'ci_cd': include_ci_cd
                                },
                                'created_at': datetime.now(),
                                'status': 'generated',
                                'quality_score': np.random.randint(80, 96)
                            }
                            
                            st.session_state.projects.append(new_project)
                            
                            st.success(f"✅ Project '{project_name}' created successfully!")
                            
                            # Show project metrics
                            st.subheader("📊 Project Metrics")
                            met_col1, met_col2, met_col3 = st.columns(3)
                            with met_col1:
                                st.metric("Files Generated", np.random.randint(15, 45))
                            with met_col2:
                                st.metric("Estimated Dev Time", f"{np.random.randint(5, 20)} days")
                            with met_col3:
                                st.metric("Quality Score", f"{new_project['quality_score']}%")
                            
                            # Show generated structure
                            with st.expander("📁 Project Structure"):
                                structure = {
                                    'src': ['app.py', 'config.py', 'models.py', 'utils.py'],
                                    'tests': ['test_app.py', 'test_models.py'],
                                    'docs': ['README.md', 'API.md'],
                                    'config': ['requirements.txt', 'Dockerfile', 'docker-compose.yml']
                                }
                                st.json(structure)
                    else:
                        st.error("Please enter a project name")
        
        with col2:
            st.subheader("📈 Coder Performance")
            
            coder_status = st.session_state.agent_status['coder']
            
            # Performance metrics
            st.metric("Projects Generated", len(st.session_state.projects))
            st.metric("Success Rate", f"{coder_status['performance']}%")
            st.metric("Avg Quality", "89%")
            st.metric("Active Tasks", "3")
            
            # Health status
            st.subheader("🩺 Coder Health")
            health_color = {
                'healthy': 'green',
                'warning': 'orange',
                'critical': 'red'
            }.get(coder_status['health'], 'gray')
            
            st.markdown(f"""
            <div style="padding: 1rem; border: 2px solid {health_color}; border-radius: 10px;">
                <p><strong>Status:</strong> {coder_status['status']}</p>
                <p><strong>Health:</strong> {coder_status['health']}</p>
                <p><strong>Performance:</strong> {coder_status['performance']}%</p>
                <p><strong>Resources:</strong> CPU: {coder_status['resources']['cpu']}% | Memory: {coder_status['resources']['memory']}%</p>
            </div>
            """, unsafe_allow_html=True)
            
            # Recent projects
            st.subheader("📋 Recent Projects")
            if st.session_state.projects:
                for project in list(reversed(st.session_state.projects))[:3]:
                    st.write(f"**{project['name']}**")
                    st.caption(f"Framework: {project['framework']} | Score: {project['quality_score']}%")
            else:
                st.info("No projects generated yet")
    
    def analytics(self):
        """Analytics dashboard"""
        st.markdown('<div class="main-header">📈 System Analytics</div>', unsafe_allow_html=True)
        
        # Generate sample data
        dates = pd.date_range(start='2024-01-01', end='2024-01-31', freq='D')
        analytics_data = {
            'Date': dates,
            'Projects_Created': np.random.randint(0, 5, len(dates)),
            'Tasks_Completed': np.random.randint(5, 25, len(dates)),
            'Agent_Errors': np.random.randint(0, 8, len(dates)),
            'System_Uptime': np.random.randint(95, 100, len(dates))
        }
        df = pd.DataFrame(analytics_data)
        
        # Overview metrics
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Projects", df['Projects_Created'].sum())
        with col2:
            st.metric("Avg Daily Tasks", round(df['Tasks_Completed'].mean(), 1))
        with col3:
            st.metric("Error Rate", f"{(df['Agent_Errors'].sum() / (len(df) * 10) * 100):.1f}%")
        with col4:
            st.metric("Avg Uptime", f"{df['System_Uptime'].mean():.1f}%")
        
        # Charts
        tab1, tab2, tab3 = st.tabs(["Trend Analysis", "Performance", "Resource Usage"])
        
        with tab1:
            st.subheader("Trend Analysis")
            
            selected_metric = st.selectbox("Select Metric", 
                ['Projects_Created', 'Tasks_Completed', 'Agent_Errors', 'System_Uptime'])
            
            fig = px.line(df, x='Date', y=selected_metric, 
                         title=f"{selected_metric.replace('_', ' ').title()} Over Time")
            st.plotly_chart(fig, use_container_width=True)
        
        with tab2:
            st.subheader("Agent Performance")
            
            # Agent performance data
            agents = list(st.session_state.agent_status.keys())
            performance = [st.session_state.agent_status[agent]['performance'] for agent in agents]
            
            fig = px.bar(x=agents, y=performance, 
                        title="Agent Performance Scores",
                        labels={'x': 'Agents', 'y': 'Performance Score (%)'})
            st.plotly_chart(fig, use_container_width=True)
        
        with tab3:
            st.subheader("Resource Usage")
            
            # Resource data
            resources_data = {
                'Agent': agents * 3,
                'Resource': ['CPU'] * len(agents) + ['Memory'] * len(agents) + ['Disk'] * len(agents),
                'Usage': (
                    [st.session_state.agent_status[agent]['resources']['cpu'] for agent in agents] +
                    [st.session_state.agent_status[agent]['resources']['memory'] for agent in agents] +
                    [st.session_state.agent_status[agent]['resources']['disk'] for agent in agents]
                )
            }
            df_resources = pd.DataFrame(resources_data)
            
            fig = px.bar(df_resources, x='Agent', y='Usage', color='Resource',
                        title="Resource Usage by Agent", barmode='group')
            st.plotly_chart(fig, use_container_width=True)
        
        # Download report
        st.subheader("📊 Reports")
        col5, col6 = st.columns(2)
        
        with col5:
            if st.button("📥 Generate Monthly Report", use_container_width=True):
                st.success("Monthly report generated successfully!")
        
        with col6:
            if st.button("📤 Export Analytics Data", use_container_width=True):
                st.info("Analytics data exported to CSV")
    
    def settings(self):
        """System settings"""
        st.markdown('<div class="main-header">⚙️ System Settings</div>', unsafe_allow_html=True)
        
        tab1, tab2, tab3, tab4 = st.tabs(["General", "Agents", "Notifications", "Backup"])
        
        with tab1:
            st.subheader("General Settings")
            
            col1, col2 = st.columns(2)
            
            with col1:
                app_name = st.text_input("Application Name", value="GUSMCP Enhanced")
                company_name = st.text_input("Company Name", value="Your Company")
                language = st.selectbox("Language", ["English", "Spanish", "French", "German"])
            
            with col2:
                timezone = st.selectbox("Time Zone", ["UTC", "EST", "PST", "CET", "IST"])
                date_format = st.selectbox("Date Format", ["YYYY-MM-DD", "MM/DD/YYYY", "DD/MM/YYYY"])
                auto_save = st.checkbox("Enable Auto-save", value=True)
            
            if st.button("💾 Save General Settings", use_container_width=True):
                st.success("General settings saved successfully!")
        
        with tab2:
            st.subheader("Agent Configuration")
            
            for agent_name in st.session_state.agent_status.keys():
                with st.expander(f"{agent_name.title()} Agent Settings"):
                    col_a, col_b = st.columns(2)
                    
                    with col_a:
                        st.number_input(f"{agent_name.title()} CPU Limit (%)", 
                                      min_value=1, max_value=100, value=50, key=f"cpu_{agent_name}")
                        st.number_input(f"{agent_name.title()} Memory Limit (MB)", 
                                      min_value=100, max_value=8192, value=1024, key=f"mem_{agent_name}")
                    
                    with col_b:
                        st.number_input(f"{agent_name.title()} Timeout (seconds)", 
                                      min_value=10, max_value=300, value=60, key=f"timeout_{agent_name}")
                        st.selectbox(f"{agent_name.title()} Log Level", 
                                   ["DEBUG", "INFO", "WARNING", "ERROR"], key=f"log_{agent_name}")
            
            if st.button("🔧 Apply Agent Settings", use_container_width=True):
                st.success("Agent settings applied successfully!")
        
        with tab3:
            st.subheader("Notification Settings")
            
            col1, col2 = st.columns(2)
            
            with col1:
                email_notifications = st.checkbox("Email Notifications", value=True)
                push_notifications = st.checkbox("Push Notifications", value=True)
                agent_alerts = st.checkbox("Agent Status Alerts", value=True)
            
            with col2:
                error_reports = st.checkbox("Error Reports", value=True)
                performance_alerts = st.checkbox("Performance Alerts", value=True)
                daily_summary = st.checkbox("Daily Summary", value=False)
            
            if st.button("🔔 Save Notification Settings", use_container_width=True):
                st.success("Notification settings saved!")
        
        with tab4:
            st.subheader("Backup & Restore")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.info("**Backup Information**")
                st.write("Last Backup: 2024-01-15 02:00")
                st.write("Backup Size: 45.2 MB")
                st.write("Next Scheduled: 2024-01-16 02:00")
                
                if st.button("💾 Create Backup", use_container_width=True):
                    with st.spinner("Creating backup..."):
                        time.sleep(2)
                    st.success("Backup created successfully!")
            
            with col2:
                st.warning("**Restore System**")
                uploaded_file = st.file_uploader("Choose backup file", type=['zip', 'json'])
                
                if uploaded_file is not None:
                    if st.button("🔄 Restore Backup", type="secondary", use_container_width=True):
                        with st.spinner("Restoring backup..."):
                            time.sleep(2)
                        st.success("Backup restored successfully!")

def main():
    """Main application entry point"""
    try:
        app = EnhancedGusmcp()
        app.run()
    except Exception as e:
        st.error(f"Application error: {str(e)}")

if __name__ == "__main__":
    main()
