"""
Project Runner Page - Execute and monitor projects
"""

import streamlit as st
from database.models import ProjectStatus

def render():
    """Render project runner"""
    
    st.title("▶️ Project Runner")
    st.markdown("---")
    
    orchestrator = st.session_state.orchestrator
    
    # Get ready projects
    result = orchestrator.list_projects(status_filter="READY")
    
    if result['status'] != 'success':
        st.error("Failed to load projects")
        return
    
    projects = result['data']['projects']
    
    if not projects:
        st.info("📭 No ready projects to run")
        st.markdown("Create a project first or wait for code generation to complete.")
        return
    
    # Project selector
    st.subheader("Select Project to Run")
    
    project_options = {f"{p['name']} ({p['project_id']})": p for p in projects}
    selected = st.selectbox(
        "Choose a project:",
        options=list(project_options.keys())
    )
    
    if selected:
        project = project_options[selected]
        
        st.markdown("---")
        
        # Project info
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown(f"### {project['name']}")
            st.markdown(f"**ID:** `{project['project_id']}`")
            st.markdown(f"**Description:** {project.get('description', 'N/A')}")
            st.markdown(f"**Version:** v{project['version']}")
        
        with col2:
            st.markdown("### Quick Stats")
            st.metric("Total Runs", project.get('run_count', 0))
            st.metric("Success Rate", 
                     f"{(project.get('success_count', 0) / max(project.get('run_count', 1), 1) * 100):.0f}%")
        
        st.markdown("---")
        
        # Run controls
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("▶️ Run Project", use_container_width=True, type="primary"):
                with st.spinner("Starting project..."):
                    run_result = orchestrator.run_project(project['project_id'])
                
                if run_result['status'] == 'success':
                    st.success(run_result['message'])
                    
                    # Show access info if available
                    if run_result['data'].get('access'):
                        access = run_result['data']['access']
                        st.info(f"**Access Method:** {access['method']}")
                        if access.get('url'):
                            st.markdown(f"**URL:** {access['url']}")
                        st.markdown(f"**Info:** {access['description']}")
                    
                    st.rerun()
                else:
                    st.error(run_result['message'])
        
        with col2:
            if st.button("📊 View Logs", use_container_width=True):
                st.session_state.selected_project_logs = project['project_id']
                st.session_state.current_page = 'logs'
                st.rerun()
        
        with col3:
            if st.button("🔄 Refresh", use_container_width=True):
                st.rerun()
        
        # Show execution output
        st.markdown("---")
        st.subheader("📄 Recent Execution Output")
        
        output_result = orchestrator.get_project_output(project['project_id'])
        
        if output_result['status'] == 'success':
            executions = output_result['data']['executions']
            
            if executions:
                latest = executions[0]
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    status_emoji = "✅" if latest['is_success'] else "❌"
                    st.metric("Status", f"{status_emoji} {'Success' if latest['is_success'] else 'Failed'}")
                with col2:
                    st.metric("Exit Code", latest.get('exit_code', 'N/A'))
                with col3:
                    duration = latest.get('duration_seconds', 0)
                    st.metric("Duration", f"{duration:.2f}s" if duration else "N/A")
                
                # Stdout
                if latest.get('stdout'):
                    with st.expander("📤 Standard Output", expanded=True):
                        st.code(latest['stdout'], language="text")
                
                # Stderr
                if latest.get('stderr'):
                    with st.expander("⚠️ Standard Error", expanded=False):
                        st.code(latest['stderr'], language="text")
            else:
                st.info("No execution history yet")

