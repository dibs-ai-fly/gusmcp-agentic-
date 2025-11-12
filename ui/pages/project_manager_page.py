"""
Project Manager Page - View dan manage projects
"""

import streamlit as st
from typing import Dict, Any
from database.models import ProjectStatus

def render():
    """Render project manager"""
    
    st.title("📂 Project Manager")
    st.markdown("---")
    
    orchestrator = st.session_state.orchestrator
    
    # Filter
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.subheader("Your Projects")
    
    with col2:
        status_filter = st.selectbox(
            "Filter",
            ["All", "READY", "RUNNING", "DRAFT", "BUILDING", "ERROR"],
            index=0
        )
    
    # Get projects
    filter_val = None if status_filter == "All" else status_filter
    result = orchestrator.list_projects(status_filter=filter_val)
    
    if result['status'] != 'success':
        st.error(f"❌ Failed to load projects: {result.get('message')}")
        return
    
    projects = result['data']['projects']
    
    if not projects:
        st.info("📭 No projects found")
        if st.button("➕ Create Your First Project"):
            st.session_state.current_page = 'create'
            st.rerun()
        return
    
    # Display projects
    for project in projects:
        render_project_card(project, orchestrator)

def render_project_card(project: Dict[str, Any], orchestrator):
    """Render single project card"""
    
    with st.expander(f"**{project['name']}** - {project['project_id']}", expanded=False):
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown(f"**Description:** {project.get('description', 'N/A')}")
            st.markdown(f"**Status:** `{project['status']}`")
            st.markdown(f"**Version:** v{project['version']}")
            st.markdown(f"**Created:** {project['created_at'][:10] if project.get('created_at') else 'N/A'}")
            
            if project.get('run_count', 0) > 0:
                st.markdown(f"**Runs:** {project['run_count']} (✅ {project['success_count']} / ❌ {project['error_count']})")
        
        with col2:
            st.markdown("**Actions:**")
            
            status = project['status']
            
            # DRAFT status - Generate Code button
            if status == ProjectStatus.DRAFT.value:
                if st.button("🔨 Generate Code", key=f"gen_{project['id']}", use_container_width=True):
                    with st.spinner("Generating code..."):
                        result = orchestrator.generate_code(project['project_id'])
                    
                    if result['status'] == 'success':
                        st.success("✅ Code generation started!")
                        st.info("⏳ Wait 10-15 seconds and refresh page")
                    else:
                        st.error(result.get('message'))
            
            # READY/STOPPED - Run button
            elif status in [ProjectStatus.READY.value, ProjectStatus.STOPPED.value]:
                if st.button("▶️ Run", key=f"run_{project['id']}", use_container_width=True):
                    with st.spinner("Starting project..."):
                        result = orchestrator.run_project(project['project_id'])
                    
                    if result['status'] == 'success':
                        st.success("✅ Project started!")
                        st.markdown(result.get('message', ''))
                    else:
                        st.error(result['message'])
            
            # RUNNING - Stop button
            elif status == ProjectStatus.RUNNING.value:
                if st.button("🛑 Stop", key=f"stop_{project['id']}", use_container_width=True):
                    with st.spinner("Stopping project..."):
                        result = orchestrator.stop_project(project['project_id'])
                    
                    if result['status'] == 'success':
                        st.success("✅ Project stopped!")
                    else:
                        st.error(result['message'])
            
            # BUILDING/REVIEWING - Status info
            elif status in [ProjectStatus.BUILDING.value, ProjectStatus.REVIEWING.value]:
                st.info(f"⏳ {status.title()}...")
                if st.button("🔄 Refresh", key=f"refresh_{project['id']}", use_container_width=True):
                    st.rerun()
            
            # ERROR - Retry button
            elif status == ProjectStatus.ERROR.value:
                if st.button("🔄 Retry", key=f"retry_{project['id']}", use_container_width=True):
                    result = orchestrator.generate_code(project['project_id'])
                    if result['status'] == 'success':
                        st.success("✅ Retry started!")
                    else:
                        st.error(result.get('message'))
            
            # View logs button (always available)
            if st.button("📊 Logs", key=f"logs_{project['id']}", use_container_width=True):
                st.session_state.selected_project_logs = project['project_id']
                st.session_state.current_page = 'logs'
                st.rerun()
            
            # Upgrade button (for READY projects)
            if status == ProjectStatus.READY.value:
                if st.button("🔧 Upgrade", key=f"upgrade_{project['id']}", use_container_width=True):
                    st.session_state.upgrade_project_id = project['project_id']

def show_upgrade_dialog(project_id: str, orchestrator):
    """Show upgrade dialog"""
    st.markdown("---")
    st.subheader("🔧 Upgrade Project")
    
    upgrade_desc = st.text_area(
        "Describe upgrade/feature to add:",
        placeholder="Example: Add audio support, fix error handling, improve performance...",
        key=f"upgrade_input_{project_id}"
    )
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("✅ Submit Upgrade", use_container_width=True):
            if upgrade_desc:
                with st.spinner("Sending upgrade request..."):
                    result = orchestrator.chat(f"upgrade {project_id} with {upgrade_desc}")
                st.success(result.get('message', 'Upgrade request sent!'))
                st.session_state.pop('upgrade_project_id', None)
            else:
                st.error("Please describe the upgrade")
    
    with col2:
        if st.button("❌ Cancel", use_container_width=True):
            st.session_state.pop('upgrade_project_id', None)
            st.rerun()
