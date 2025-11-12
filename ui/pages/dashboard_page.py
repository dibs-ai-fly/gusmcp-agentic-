"""
Dashboard page - Overview sistem
"""

import streamlit as st
from database.db_utils import get_user_stats, get_user_projects
from database.models import ProjectStatus

def render():
    """Render dashboard"""
    
    st.title("🏠 Dashboard")
    st.markdown("---")
    
    orchestrator = st.session_state.orchestrator
    
    # Get system status
    status_result = orchestrator.get_system_status()
    
    if status_result['status'] == 'success':
        data = status_result['data']
        
        # Stats cards
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Total Projects",
                data['projects']['total_projects'],
                delta=None
            )
        
        with col2:
            st.metric(
                "Ready Projects",
                data['projects']['ready_projects'],
                delta=None
            )
        
        with col3:
            st.metric(
                "Running Now",
                data['running']['count'],
                delta=None
            )
        
        with col4:
            if data['user']['is_admin']:
                st.metric("Account Type", "Admin", delta=None)
            else:
                st.metric("Account Type", "User", delta=None)
        
        st.markdown("---")
        
        # Two columns layout
        col_left, col_right = st.columns([2, 1])
        
        with col_left:
            render_recent_projects()
        
        with col_right:
            render_running_projects(data['running'])
    else:
        st.error(f"❌ Failed to load dashboard: {status_result.get('message', 'Unknown error')}")

def render_recent_projects():
    """Render recent projects"""
    
    st.subheader("📂 Recent Projects")
    
    projects = get_user_projects(st.session_state.user['id'])
    
    if not projects:
        st.info("📭 No projects yet. Create your first project!")
        if st.button("➕ Create Project"):
            st.session_state.current_page = 'create'
            st.rerun()
        return
    
    # Show last 5 projects
    for project in projects[:5]:
        with st.container():
            col1, col2, col3 = st.columns([3, 1, 1])
            
            with col1:
                st.markdown(f"**{project['name']}**")
                st.caption(f"ID: {project['project_id']}")
            
            with col2:
                status = project['status']
                if status == ProjectStatus.READY.value:
                    st.success(status.upper())
                elif status == ProjectStatus.RUNNING.value:
                    st.info(status.upper())
                elif status == ProjectStatus.ERROR.value:
                    st.error(status.upper())
                else:
                    st.warning(status.upper())
            
            with col3:
                if st.button("View", key=f"view_{project['id']}"):
                    st.session_state.selected_project = project['project_id']
                    st.session_state.current_page = 'projects'
                    st.rerun()
            
            st.markdown("---")

def render_running_projects(running_data):
    """Render running projects"""
    
    st.subheader("▶️ Running Projects")
    
    running_projects = running_data.get('projects', [])
    
    if not running_projects:
        st.info("💤 No projects currently running")
        return
    
    for proj in running_projects:
        with st.container():
            st.markdown(f"**{proj['project_id']}**")
            
            # Uptime
            uptime = proj['uptime_seconds']
            minutes = int(uptime // 60)
            seconds = int(uptime % 60)
            st.caption(f"⏱️ Uptime: {minutes}m {seconds}s")
            
            # Stop button
            if st.button("🛑 Stop", key=f"stop_{proj['project_id']}"):
                orchestrator = st.session_state.orchestrator
                result = orchestrator.stop_project(proj['project_id'])
                
                if result['status'] == 'success':
                    st.success(result['message'])
                    st.rerun()
                else:
                    st.error(result['message'])
            
            st.markdown("---")

