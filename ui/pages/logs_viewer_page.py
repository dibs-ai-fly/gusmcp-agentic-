"""
Logs Viewer Page - View project logs dan execution history
"""

import streamlit as st
from datetime import datetime

def render():
    """Render logs viewer"""
    
    st.title("📊 Logs Viewer")
    st.markdown("---")
    
    orchestrator = st.session_state.orchestrator
    
    # Project selector
    result = orchestrator.list_projects()
    
    if result['status'] != 'success':
        st.error("Failed to load projects")
        return
    
    projects = result['data']['projects']
    
    if not projects:
        st.info("📭 No projects available")
        return
    
    # Select project
    project_options = {f"{p['name']} ({p['project_id']})": p['project_id'] for p in projects}
    
    # Pre-select if coming from another page
    default_index = 0
    if st.session_state.get('selected_project_logs'):
        selected_id = st.session_state.selected_project_logs
        for idx, (label, proj_id) in enumerate(project_options.items()):
            if proj_id == selected_id:
                default_index = idx
                break
        st.session_state.selected_project_logs = None  # Clear
    
    selected = st.selectbox(
        "Select Project:",
        options=list(project_options.keys()),
        index=default_index
    )
    
    if not selected:
        return
    
    project_id = project_options[selected]
    
    # Tabs for different views
    tab1, tab2, tab3 = st.tabs(["📋 System Logs", "🔄 Execution History", "📈 Statistics"])
    
    with tab1:
        render_system_logs(project_id)
    
    with tab2:
        render_execution_history(project_id)
    
    with tab3:
        render_statistics(project_id)

def render_system_logs(project_id: str):
    """Render system logs"""
    
    orchestrator = st.session_state.orchestrator
    
    # Controls
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        log_limit = st.slider("Number of logs", 10, 200, 50)
    
    with col2:
        level_filter = st.selectbox(
            "Level Filter",
            ["All", "ERROR", "WARNING", "INFO", "DEBUG"]
        )
    
    with col3:
        if st.button("🔄 Refresh", use_container_width=True):
            st.rerun()
    
    # Get logs
    result = orchestrator.get_project_logs(project_id, limit=log_limit)
    
    if result['status'] != 'success':
        st.error(f"Failed to load logs: {result.get('message')}")
        return
    
    logs = result['data']['logs']
    
    # Filter by level
    if level_filter != "All":
        logs = [log for log in logs if log['level'].upper() == level_filter]
    
    if not logs:
        st.info("📭 No logs found")
        return
    
    st.markdown(f"**Showing {len(logs)} logs**")
    st.markdown("---")
    
    # Display logs
    for log in logs:
        render_log_entry(log)

def render_log_entry(log: dict):
    """Render single log entry"""
    
    level = log['level'].upper()
    timestamp = log.get('created_at', '')[:19]
    message = log['message']
    source = log.get('source', 'system')
    
    # Color based on level
    if level == 'ERROR':
        with st.container():
            st.error(f"**[{timestamp}] [{level}] [{source}]**\n\n{message}")
    elif level == 'WARNING':
        with st.container():
            st.warning(f"**[{timestamp}] [{level}] [{source}]**\n\n{message}")
    elif level == 'DEBUG':
        with st.container():
            st.code(f"[{timestamp}] [{level}] [{source}]\n{message}", language="text")
    else:
        with st.container():
            st.info(f"**[{timestamp}] [{level}] [{source}]**\n\n{message}")

def render_execution_history(project_id: str):
    """Render execution history"""
    
    orchestrator = st.session_state.orchestrator
    
    # Controls
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.markdown("### Execution History")
    
    with col2:
        if st.button("🔄 Refresh", key="refresh_exec", use_container_width=True):
            st.rerun()
    
    # Get executions
    result = orchestrator.get_project_output(project_id)
    
    if result['status'] != 'success':
        st.error("Failed to load executions")
        return
    
    executions = result['data']['executions']
    
    if not executions:
        st.info("📭 No execution history")
        return
    
    st.markdown(f"**Total Executions: {len(executions)}**")
    st.markdown("---")
    
    # Display executions
    for idx, execution in enumerate(executions):
        render_execution_card(execution, idx)

def render_execution_card(execution: dict, idx: int):
    """Render single execution card"""
    
    with st.expander(
        f"Execution #{execution['id']} - {'✅ Success' if execution['is_success'] else '❌ Failed'}",
        expanded=(idx == 0)
    ):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Status", "✅ Success" if execution['is_success'] else "❌ Failed")
        
        with col2:
            st.metric("Exit Code", execution.get('exit_code', 'N/A'))
        
        with col3:
            duration = execution.get('duration_seconds')
            if duration:
                st.metric("Duration", f"{duration:.2f}s")
            else:
                st.metric("Duration", "N/A")
        
        # Timestamps
        st.markdown("**Started:** " + execution.get('started_at', 'N/A')[:19])
        if execution.get('ended_at'):
            st.markdown("**Ended:** " + execution['ended_at'][:19])
        
        st.markdown("---")
        
        # Output tabs
        tab1, tab2 = st.tabs(["📤 stdout", "⚠️ stderr"])
        
        with tab1:
            stdout = execution.get('stdout', '')
            if stdout:
                st.code(stdout, language="text")
            else:
                st.caption("No standard output")
        
        with tab2:
            stderr = execution.get('stderr', '')
            if stderr:
                st.code(stderr, language="text")
            else:
                st.caption("No error output")
        
        # Error message
        if execution.get('error_message'):
            st.markdown("---")
            st.error(f"**Error:** {execution['error_message']}")

def render_statistics(project_id: str):
    """Render project statistics"""
    
    from database.db_utils import get_project_by_project_id, get_project_stats
    
    project = get_project_by_project_id(project_id)
    
    if not project:
        st.error("Project not found")
        return
    
    stats = get_project_stats(project['id'])
    
    st.markdown("### 📈 Project Statistics")
    st.markdown("---")
    
    # Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Runs", stats['run_count'])
    
    with col2:
        st.metric("Successful", stats['success_count'])
    
    with col3:
        st.metric("Failed", stats['error_count'])
    
    with col4:
        success_rate = (stats['success_count'] / max(stats['run_count'], 1)) * 100
        st.metric("Success Rate", f"{success_rate:.1f}%")
    
    st.markdown("---")
    
    # Log statistics
    col1, col2 = st.columns(2)
    
    with col1:
        st.metric("Total Logs", stats['total_logs'])
    
    with col2:
        st.metric("Error Logs", stats['error_logs'])
    
    st.markdown("---")
    
    # Project info
    st.markdown("### ℹ️ Project Information")
    st.markdown(f"**Version:** v{stats['version']}")
    st.markdown(f"**Status:** `{project['status']}`")
    st.markdown(f"**Created:** {project['created_at'][:19] if project.get('created_at') else 'N/A'}")
    st.markdown(f"**Last Run:** {project['last_run_at'][:19] if project.get('last_run_at') else 'Never'}")
    
    # Dependencies
    if project.get('dependencies'):
        st.markdown("### 📦 Dependencies")
        for dep in project['dependencies']:
            st.code(f"pip install {dep}", language="bash")

